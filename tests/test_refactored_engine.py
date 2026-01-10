"""
Tests for Refactored Pipeline Engine (Dependency Injection)
"""
import pytest
from unittest.mock import MagicMock, patch
from dataclasses import dataclass

# Add src to path if needed (though pytest usually handles it)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from application.pipeline.engine import PipelineEngine
from domain import ProcessingContext, ProcessingStatus, ProcessingStage, Video, ClipSuggestion
from domain.interfaces import VideoSourceMetadata

@pytest.fixture
def mock_video_source():
    source = MagicMock()
    # Setup default return values
    source.validate_url.return_value = "video123"
    source.get_metadata.return_value = VideoSourceMetadata(
        id="video123",
        title="Test Video",
        channel="Test Channel",
        duration=100,
        thumbnail_url="http://thumb",
        url="http://youtube"
    )
    source.download_video.return_value = "/path/to/video.mp4"
    source.get_subtitles.return_value = None
    return source

@pytest.fixture
def mock_ai_curator():
    curator = MagicMock()
    curator.is_configured.return_value = True
    return curator

@pytest.fixture
def mock_cropper():
    return MagicMock()

@pytest.fixture
def mock_subtitler():
    return MagicMock()

def test_pipeline_engine_initialization_with_mocks(
    mock_video_source, mock_ai_curator, mock_cropper, mock_subtitler
):
    """Test that we can inject dependencies."""
    engine = PipelineEngine(
        video_source=mock_video_source,
        ai_curator=mock_ai_curator,
        cropper=mock_cropper,
        subtitler=mock_subtitler
    )
    
    assert engine.video_source == mock_video_source
    assert engine.cropper == mock_cropper

def test_pipeline_execution_calls_services(
    mock_video_source, mock_ai_curator, mock_cropper, mock_subtitler
):
    """Test full pipeline run delegates to injected services."""
    
    # Setup Mocks
    # Mock media_processor to avoid FFmpeg calls
    # Mock transcriber to avoid PyTorch calls
    with patch("application.services.curation_service") as mock_curation_service, \
         patch("application.pipeline.engine.media_processor") as mock_media_processor, \
         patch("application.pipeline.engine.transcriber") as mock_transcriber:
        
        # Setup transcriber return value
        mock_transcriber.transcribe.return_value = [
            {'start': 0.0, 'end': 10.0, 'text': 'Test transcript segment'}
        ]
        # result of analyze_for_viral_segments
        mock_result = MagicMock()
        mock_result.suggestions = [
            ClipSuggestion(
                start_time=0.0, 
                end_time=10.0, 
                viral_score=90, 
                hook_description="Hook", 
                trigger_reason="Trigger", 
                transcript="Transcript"
            )
        ]
        mock_curation_service.analyze_for_viral_segments.return_value = mock_result
        
        # Initialize Engine
        engine = PipelineEngine(
            video_source=mock_video_source,
            ai_curator=mock_ai_curator,
            cropper=mock_cropper,
            subtitler=mock_subtitler
        )
        
        # Run Pipeline
        ctx = engine.run_sync("http://valid.url")
        
        # Verify Success
        assert ctx.status == ProcessingStatus.COMPLETE
        assert len(ctx.suggestions) == 1
        
        # Verify Delegations
        mock_video_source.validate_url.assert_called_once()
        mock_video_source.get_metadata.assert_called_once()
        mock_video_source.download_video.assert_called_once()
        
        # Verify Cropper called (once per clip)
        mock_cropper.crop_clip.assert_called_once()
        
        # Verify Subtitler called (once per clip)
        mock_subtitler.process_clip.assert_called_once()

def test_pipeline_failure_handling(mock_video_source):
    """Test pipeline gracefully handles errors from injected services."""
    mock_video_source.validate_url.side_effect = Exception("Validation Failed")
    
    engine = PipelineEngine(video_source=mock_video_source)
    ctx = engine.run_sync("http://bad.url")
    
    assert ctx.status == ProcessingStatus.FAILED
    assert "Validation Failed" in ctx.error_message
