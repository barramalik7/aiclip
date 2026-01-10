"""
AI Viral Clipper - Curation Service
Business logic for viral content analysis and scoring.
"""
from typing import List, Optional
from dataclasses import dataclass

from core.models import ClipSuggestion
from core.exceptions import AIError, NoViralSegmentsError
from adapters import gemini_adapter
from shared import logger
from core.interfaces import AICuratorProtocol

@dataclass
class CurationResult:
    """Result of the curation process."""
    suggestions: List[ClipSuggestion]
    total_analyzed: int
    top_score: int
    avg_score: float


class CurationService:
    """
    Service for AI-powered viral content curation.
    Orchestrates transcript analysis and segment scoring.
    """
    
    def __init__(self, min_score_threshold: int = 60):
        """
        Initialize curation service.
        
        Args:
            min_score_threshold: Minimum viral score to include (0-100)
        """
        self.min_score_threshold = min_score_threshold
    
    def analyze_for_viral_segments(
        self,
        transcript: str,
        video_duration: int,
        curator: Optional[AICuratorProtocol] = None,
        min_segment_length: float = 30.0,
        max_segments: int = 5
    ) -> CurationResult:
        """
        Analyze transcript and return curated viral segments.
        
        Args:
            transcript: Full video transcript with timestamps
            video_duration: Total video duration in seconds
            curator: Injected AI curator (optional)
            min_segment_length: Minimum segment length in seconds
            max_segments: Maximum number of segments to return
            
        Returns:
            CurationResult with filtered and scored suggestions
            
        Raises:
            AIError: If AI analysis fails
            NoViralSegmentsError: If no viral segments found
        """
        # Use injected curator or fallback to singleton (for backward compatibility)
        final_curator = curator or gemini_adapter

        if not final_curator.is_configured():
            raise AIError(
                "Gemini API not configured",
                "Please add your GEMINI_API_KEY to the .env file to enable AI analysis."
            )
        
        logger.info(f"Starting curation for {video_duration}s video")
        
        # Get AI suggestions
        suggestions = final_curator.analyze_transcript(
            transcript=transcript,
            video_duration=video_duration,
            min_segment_length=min_segment_length,
            max_segments=max_segments
        )
        
        if not suggestions:
            raise NoViralSegmentsError()
        
        # Filter by score threshold
        filtered = [s for s in suggestions if s.viral_score >= self.min_score_threshold]
        
        if not filtered:
            logger.warning(f"No segments above threshold ({self.min_score_threshold})")
            # Return top suggestion anyway if all are below threshold
            filtered = suggestions[:1]
        
        # Calculate stats
        scores = [s.viral_score for s in filtered]
        top_score = max(scores)
        avg_score = sum(scores) / len(scores)
        
        logger.info(f"Curation complete: {len(filtered)} segments, top score: {top_score}")
        
        return CurationResult(
            suggestions=filtered,
            total_analyzed=len(suggestions),
            top_score=top_score,
            avg_score=avg_score
        )
    
    def refine_segment_timing(
        self,
        suggestion: ClipSuggestion,
        full_transcript: str
    ) -> ClipSuggestion:
        """
        Refine segment timing to align with natural speech boundaries.
        
        Args:
            suggestion: Original suggestion with timestamps
            full_transcript: Complete transcript for context
            
        Returns:
            Refined ClipSuggestion with adjusted timing
        """
        # TODO: Implement transcript-aware boundary refinement
        # For now, just add buffer
        buffer = 0.5
        
        refined = ClipSuggestion(
            start_time=max(0, suggestion.start_time - buffer),
            end_time=suggestion.end_time + buffer,
            viral_score=suggestion.viral_score,
            hook_description=suggestion.hook_description,
            trigger_reason=suggestion.trigger_reason,
            transcript=suggestion.transcript
        )
        
        return refined
    
    def batch_score_hooks(
        self,
        suggestions: List[ClipSuggestion]
    ) -> List[ClipSuggestion]:
        """
        Enhance suggestions with detailed hook scoring.
        
        Args:
            suggestions: List of suggestions to score
            
        Returns:
            Enhanced suggestions with hook scores
        """
        enhanced = []
        
        for suggestion in suggestions:
            # Get first 50 chars for hook analysis
            hook_text = suggestion.transcript[:100] if suggestion.transcript else ""
            
            if hook_text and gemini_adapter.is_configured():
                hook_result = gemini_adapter.score_hook(hook_text)
                
                # Blend hook score into viral score (20% weight)
                hook_score = hook_result.get("score", 50)
                blended_score = int(suggestion.viral_score * 0.8 + hook_score * 0.2)
                
                enhanced_suggestion = ClipSuggestion(
                    start_time=suggestion.start_time,
                    end_time=suggestion.end_time,
                    viral_score=blended_score,
                    hook_description=hook_result.get("reason", suggestion.hook_description),
                    trigger_reason=suggestion.trigger_reason,
                    transcript=suggestion.transcript
                )
                enhanced.append(enhanced_suggestion)
            else:
                enhanced.append(suggestion)
        
        return enhanced


# Global singleton
curation_service = CurationService()
