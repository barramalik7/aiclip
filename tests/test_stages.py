"""
Unit tests for isolated Pipeline Stages (Phase 3).
Tests each stage class with mocked dependencies.
"""
import pytest
from unittest.mock import MagicMock, patch, ANY
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from domain import ProcessingContext, ProcessingStatus, ProcessingStage, StageResult, VideoSourceMetadata
from application.pipeline.stages import (
    IngestStage, ExtractStage, AnalyzeStage, 
    CutStage, CropStage, SubtitleStage
)

# === Fixtures ===

@pytest.fixture
def mock_ctx():
    return ProcessingContext(
        video_id="test_vid",
        url="http://test.url",
        status=ProcessingStatus.PENDING,
        style_name="modern_tiktok"
    )

@pytest.fixture
def mock_video_source():
    source = MagicMock()
    source.get_metadata.return_value = VideoSourceMetadata(
        id="test_vid", title="Test Title", channel="Test Channel", 
        duration=120, thumbnail_url="thumb", url="url"
    )
    source.download_video.return_value = "/tmp/video.mp4"
    source.get_subtitles.return_value = None
    return source

# === Ingest Stage Tests ===

def test_ingest_stage_success(mock_video_source, mock_ctx):
    stage = IngestStage(mock_video_source)
    result = stage.execute(mock_ctx)
    
    assert result.success is True
    assert result.stage == ProcessingStage.INGEST
    assert result.data.id == "test_vid"
    assert mock_ctx.metadata.title == "Test Title"
    assert mock_ctx.duration == 120

def test_ingest_stage_error(mock_video_source, mock_ctx):
    mock_video_source.get_metadata.side_effect = Exception("API Error")
    stage = IngestStage(mock_video_source)
    result = stage.execute(mock_ctx)
    
    assert result.success is False
    assert "API Error" in result.error

# === Analyze Stage Tests ===

def test_analyze_stage_success(mock_ctx):
    # Mock dependencies
    mock_curator = MagicMock()
    mock_transcriber = MagicMock()
    mock_transcriber.transcribe.return_value = []
    
    # Mock curation service return
    mock_suggestions = [MagicMock(viral_score=90)]
    mock_curation_result = MagicMock(suggestions=mock_suggestions)
    
    # Needs to patch where AnalyzeStage imports it: inside implementation
    # But since it does local import, we patch 'application.services.curation_service.curation_service'
    with patch("application.services.curation_service.curation_service") as mock_service:
        mock_service.analyze_for_viral_segments.return_value = mock_curation_result
        
        stage = AnalyzeStage(mock_curator, mock_transcriber)
        # Pre-set video path
        mock_ctx.video_path = "/tmp/video.mp4"
        
        result = stage.execute(mock_ctx)
        
        assert result.success is True
        assert result.stage == ProcessingStage.ANALYZE
        assert len(result.data) == 1
        assert mock_ctx.suggestions == mock_suggestions
        
        # Verify call to service
        mock_service.analyze_for_viral_segments.assert_called_once()


def test_analyze_stage_fallback_on_error(mock_ctx):
    mock_curator = MagicMock()
    mock_transcriber = MagicMock()
    
    with patch("application.services.curation_service.curation_service") as mock_service:
        mock_service.analyze_for_viral_segments.side_effect = Exception("AI Failed")
        
        stage = AnalyzeStage(mock_curator, mock_transcriber)
        mock_ctx.video_path = "/tmp/video.mp4"
        
        result = stage.execute(mock_ctx)
        
        # Should return success True but with fallback data
        assert result.success is True
        assert len(mock_ctx.suggestions) == 1
        assert "Fallback" in mock_ctx.suggestions[0].hook_description

# === Crop Stage Tests ===

def test_crop_stage_calls_cropper(mock_ctx):
    mock_cropper = MagicMock()
    stage = CropStage(mock_cropper)
    
    # Setup context
    mock_ctx.video_id = "test_vid"
    mock_ctx.suggestions = [MagicMock(), MagicMock()] # 2 clips
    
    with patch("application.pipeline.stages.crop_stage.settings") as mock_settings:
        mock_settings.temp_dir = Path("/tmp")
        
        result = stage.execute(mock_ctx)
        
        assert result.success is True
        assert mock_cropper.crop_clip.call_count == 2

