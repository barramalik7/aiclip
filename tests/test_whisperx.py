"""
Integration test for WhisperX Transcriber.
"""
import sys
import pytest
from unittest.mock import MagicMock, patch

@pytest.fixture
def mock_whisperx_modules():
    # Create a mock module
    mock_wx = MagicMock()
    
    # Mock load_model
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {
        "segments": [{"text": "Hello world", "start": 0.0, "end": 2.0}],
        "language": "en"
    }
    mock_wx.load_model.return_value = mock_model
    
    # Mock load_align_model
    mock_wx.load_align_model.return_value = (MagicMock(), MagicMock())
    
    # Mock align
    mock_wx.align.return_value = {
        "segments": [
            {"text": "Hello world", "start": 0.1, "end": 1.9, "words": []}
        ]
    }

    # Patch sys.modules to prevent ImportErrors
    with patch.dict(sys.modules, {"whisperx": mock_wx}):
        # NOW import the module that depends on whisperx
        from infrastructure.ai.transcriber import Transcriber
        yield mock_wx, Transcriber

def test_transcriber_initialization(mock_whisperx_modules):
    """Test that Transcriber initializes lazy loading correctly."""
    mock_wx, TranscriberClass = mock_whisperx_modules
    
    transcriber = TranscriberClass()
    assert transcriber._model is None
    
    # Trigger load
    assert transcriber.model is not None
    mock_wx.load_model.assert_called_once()

def test_transcription_pipeline(mock_whisperx_modules):
    """Test the full transcribe + align pipeline."""
    mock_wx, TranscriberClass = mock_whisperx_modules
    transcriber = TranscriberClass()
    
    # Mock settings to force CPU or CUDA as needed for test stability
    with patch("infrastructure.ai.transcriber.settings") as mock_settings:
        mock_settings.whisper_model = "large-v3"
        mock_settings.use_gpu = False
        
        segments = transcriber.transcribe("dummy_audio.mp4")
        
        # Check flow
        mock_wx.load_model.assert_called()
        mock_wx.load_align_model.assert_called_with(language_code="en", device=transcriber.device)
        mock_wx.align.assert_called()
        
        # Check result
        assert len(segments) == 1
        assert segments[0]["start"] == 0.1  # Aligned time
        assert segments[0]["end"] == 1.9
