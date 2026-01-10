"""
AI Viral Clipper - Gemini AI Adapter
Integration with gemini-3-flash-preview for viral segment analysis.
"""
from typing import List, Optional
from dataclasses import dataclass
import json

from google import genai
from google.genai import types

from core.models import ClipSuggestion
from core.exceptions import AIError
from shared import logger, settings


# === Response Schema for Structured Output ===

VIRAL_SEGMENT_SCHEMA = {
    "type": "object",
    "properties": {
        "segments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "start_time": {
                        "type": "number",
                        "description": "Start timestamp in seconds"
                    },
                    "end_time": {
                        "type": "number",
                        "description": "End timestamp in seconds"
                    },
                    "viral_score": {
                        "type": "integer",
                        "minimum": 0,
                        "maximum": 100,
                        "description": "Predicted virality score (0-100)"
                    },
                    "hook_description": {
                        "type": "string",
                        "description": "Description of the hook in the first 3 seconds"
                    },
                    "trigger_reason": {
                        "type": "string",
                        "description": "Why this segment is shareable (controversy, humor, emotion, hack, etc.)"
                    },
                    "transcript": {
                        "type": "string",
                        "description": "The transcript text for this segment"
                    }
                },
                "required": ["start_time", "end_time", "viral_score", "hook_description", "trigger_reason", "transcript"]
            }
        }
    },
    "required": ["segments"]
}


# === Social Media Strategist Prompt ===

STRATEGIST_PROMPT = """Act as a Social Media Strategist specializing in viral short-form content for TikTok, YouTube Shorts, and Instagram Reels.

Analyze the provided video transcript and identify 10 distinct segments (minimum 60 seconds each) that have the HIGHEST potential to go viral.

For each segment, evaluate:
1. **Hook Strength** (first 3 seconds): Does it immediately grab attention?
2. **Retention Potential**: Will viewers watch until the end?
3. **Shareability Trigger**: Why would someone share this? (controversy, unexpected humor, high emotion, actionable hack, relatable moment, etc.)

IMPORTANT CRITERIA:
- Segments must be at least 60 seconds long
- Look for natural speech breaks (don't cut mid-sentence)
- Prioritize moments with strong emotional peaks
- Consider trend relevance and platform preferences

Return your analysis as structured JSON with the exact timestamps and reasoning.
"""


class GeminiAdapter:
    """
    Adapter for Google Gemini 3 Flash API.
    Uses structured output for reliable JSON responses.
    """
    
    MODEL_ID = "gemini-3-flash-preview"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini client.
        
        Args:
            api_key: Gemini API key. Falls back to settings.gemini_api_key
        """
        self.api_key = api_key or settings.gemini_api_key
        
        if not self.api_key:
            logger.warning("Gemini API key not configured")
            self._client = None
        else:
            self._client = genai.Client(api_key=self.api_key)
            logger.info(f"Gemini adapter initialized with model: {self.MODEL_ID}")
    
    def analyze_transcript(
        self,
        transcript: str,
        video_duration: int,
        min_segment_length: float = 30.0,
        max_segments: int = 5
    ) -> List[ClipSuggestion]:
        """
        Analyze transcript for viral segments using Social Media Strategist prompt.
        
        Args:
            transcript: Full video transcript with timestamps
            video_duration: Total video duration in seconds
            min_segment_length: Minimum segment length in seconds
            max_segments: Maximum number of segments to return
            
        Returns:
            List of ClipSuggestion objects with viral analysis
        """
        if not self._client:
            raise AIError(
                "Gemini API key not configured",
                "Please add your GEMINI_API_KEY to the .env file"
            )
        
        # Build the analysis request
        user_prompt = f"""
VIDEO DURATION: {video_duration} seconds
MINIMUM SEGMENT LENGTH: {min_segment_length} seconds
MAXIMUM SEGMENTS: {max_segments}

TRANSCRIPT:
{transcript}

Analyze this transcript and identify the most viral segments.
"""
        
        try:
            logger.info("Sending transcript to Gemini for viral analysis...")
            
            response = self._client.models.generate_content(
                model=self.MODEL_ID,
                contents=[
                    types.Content(
                        role="user",
                        parts=[types.Part(text=STRATEGIST_PROMPT + "\n\n" + user_prompt)]
                    )
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=VIRAL_SEGMENT_SCHEMA,
                    temperature=0.7,
                    max_output_tokens=4096
                )
            )
            
            # Parse structured response
            result = json.loads(response.text)
            segments = result.get("segments", [])
            
            logger.info(f"Gemini identified {len(segments)} viral segments")
            
            # Convert to domain models
            suggestions = []
            for seg in segments:
                # Validate segment length
                duration = seg["end_time"] - seg["start_time"]
                if duration < min_segment_length:
                    logger.debug(f"Skipping short segment: {duration:.1f}s")
                    continue
                
                suggestion = ClipSuggestion(
                    start_time=float(seg["start_time"]),
                    end_time=float(seg["end_time"]),
                    viral_score=int(seg["viral_score"]),
                    hook_description=seg["hook_description"],
                    trigger_reason=seg["trigger_reason"],
                    transcript=seg["transcript"]
                )
                suggestions.append(suggestion)
            
            # Sort by viral score (highest first)
            suggestions.sort(key=lambda x: x.viral_score, reverse=True)
            
            return suggestions[:max_segments]
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response: {e}")
            raise AIError(
                f"Invalid JSON from Gemini: {e}",
                "AI returned an unexpected response format. Please try again."
            )
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise AIError(
                f"Gemini API error: {e}",
                "Failed to analyze video. Please check your API key and try again."
            )
    
    def score_hook(self, text: str) -> dict:
        """
        Quick hook strength analysis for a single text segment.
        
        Args:
            text: The opening text to analyze
            
        Returns:
            Dict with score and reasoning
        """
        if not self._client:
            return {"score": 0, "reason": "API not configured"}
        
        prompt = f"""Rate the hook strength of this opening line for a short-form video (0-100).
Consider: attention-grabbing power, curiosity gap, emotional impact.

TEXT: "{text}"

Return JSON with "score" (integer 0-100) and "reason" (string explanation).
"""
        
        try:
            response = self._client.models.generate_content(
                model=self.MODEL_ID,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.5
                )
            )
            return json.loads(response.text)
        except Exception as e:
            logger.warning(f"Hook scoring failed: {e}")
            return {"score": 50, "reason": "Could not analyze"}
    
    def is_configured(self) -> bool:
        """Check if the adapter is properly configured."""
        return self._client is not None


# Global singleton
gemini_adapter = GeminiAdapter()
