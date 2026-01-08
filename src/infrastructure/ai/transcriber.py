"""
AI Viral Clipper - WhisperX Transcriber
"""
from typing import List, Dict, Any
import torch
import whisperx
from shared import logger, settings

# CONN-008 FIX: PyTorch 2.6 changed weights_only default to True
# Pyannote/WhisperX models use omegaconf which isn't in the safe globals list
try:
    from omegaconf import ListConfig, DictConfig
    torch.serialization.add_safe_globals([ListConfig, DictConfig])
except ImportError:
    # Fallback if omegaconf not available - monkey-patch torch.load
    _original_torch_load = torch.load
    def _patched_torch_load(*args, **kwargs):
        if 'weights_only' not in kwargs:
            kwargs['weights_only'] = False
        return _original_torch_load(*args, **kwargs)
    torch.load = _patched_torch_load
    logger.warning("omegaconf not found, using torch.load fallback for model loading")

class Transcriber:
    """
    Wrapper around WhisperX for precise transcription and alignment.
    Uses 'faster-whisper' backend and Phoneme Alignment.
    """
    
    def __init__(self):
        self._model = None
        self._align_model = None
        self._align_metadata = None
        self.device = "cuda" if settings.use_gpu and torch.cuda.is_available() else "cpu"
        # Use int8 quantization to fit in 8GB VRAM
        self.compute_type = "int8" if self.device == "cuda" else "float32"
        
    @property
    def model(self):
        """Lazy load the WhisperX model."""
        if self._model is None:
            model_name = settings.whisper_model
            logger.info(f"Loading WhisperX model: {model_name} on {self.device} ({self.compute_type})...")
            
            try:
                self._model = whisperx.load_model(
                    model_name, 
                    self.device, 
                    compute_type=self.compute_type
                )
                logger.info(f"WhisperX model loaded successfully on {self.device}")
            except Exception as e:
                error_msg = str(e)
                # Fallback for int8 error on incompatible CUDA cards
                if "int8" in error_msg and self.compute_type == "int8":
                    logger.warning(f"Int8 quantization failed ({error_msg}), falling back to float16...")
                    self.compute_type = "float16"
                    self._model = whisperx.load_model(
                        model_name, 
                        self.device, 
                        compute_type=self.compute_type
                    )
                    logger.info("WhisperX model loaded with float16 fallback")
                else:
                    logger.error(f"Failed to load WhisperX model: {error_msg}")
                    if "Pipeline" in error_msg:
                        logger.error("TIP: This error often occurs due to missing CTranslate2 or inconsistent WhisperX dependencies. Try 'pip install ctranslate2' or reinstalling whisperx.")
                    if "cuda" in self.device.lower() and ("cublas" in error_msg or "cudnn" in error_msg):
                        logger.error("TIP: CUDA libraries are missing or incompatible. Check your NVIDIA driver and CUDA toolkit versions.")
                    raise
                
        return self._model
    
    def _get_align_model(self, language_code: str):
        """Lazy load alignment model for specific language."""
        if self._align_model is None:
            logger.info(f"Loading alignment model for language: {language_code}...")
            try:
                self._align_model, self._align_metadata = whisperx.load_align_model(
                    language_code=language_code, 
                    device=self.device
                )
            except Exception as e:
                logger.error(f"Failed to load alignment model: {e}")
                # Don't crash, just alignment will be skipped
                return None, None
                
        return self._align_model, self._align_metadata
    
    def transcribe(self, audio_path: str) -> List[Dict[str, Any]]:
        """
        Transcribe and align audio file.
        
        Args:
            audio_path: Path to audio/video file
            
        Returns:
            List of segments with precise 'start', 'end' timestamps
        """
        logger.info(f"Transcribing with WhisperX: {audio_path}")
        
        # 1. Transcribe (Faster-Whisper backend)
        # batch_size=16 is conservative for 8GB VRAM
        # chunk_size=30 optimization for long videos to prevent OOM
        result = self.model.transcribe(audio_path, batch_size=16, chunk_size=30)
        segments = result["segments"]
        language = result["language"]
        
        logger.info(f"Initial transcription complete. Detected language: {language}")
        
        # 2. Align (Phoneme Alignment)
        align_model, align_meta = self._get_align_model(language)
        
        if align_model:
            logger.info("Aligning timestamps...")
            try:
                aligned_result = whisperx.align(
                    segments, 
                    align_model, 
                    align_meta, 
                    audio_path, 
                    self.device, 
                    return_char_alignments=False
                )
                segments = aligned_result["segments"]
                logger.info("Alignment complete")
            except Exception as e:
                logger.warning(f"Alignment failed (using raw timestamps): {e}")
        else:
            logger.warning("Skipping alignment (model not available)")
            
        return segments

transcriber = Transcriber()
