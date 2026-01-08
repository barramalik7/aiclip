"""
AI Viral Clipper - Test Suite
Unit and integration tests for core functionality.
"""
import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestDomainModels:
    """Tests for domain models."""
    
    def test_video_creation(self):
        """Test Video model creation."""
        from domain import Video
        
        video = Video(
            id="test123",
            url="https://youtube.com/watch?v=test123",
            title="Test Video",
            channel="Test Channel",
            duration=120
        )
        
        assert video.id == "test123"
        assert video.title == "Test Video"
        assert video.duration == 120
    
    def test_clip_suggestion_creation(self):
        """Test ClipSuggestion model creation."""
        from domain import ClipSuggestion
        
        suggestion = ClipSuggestion(
            start_time=10.0,
            end_time=45.0,
            viral_score=85,
            hook_description="Strong hook",
            trigger_reason="Controversial",
            transcript="Test transcript"
        )
        
        assert suggestion.start_time == 10.0
        assert suggestion.end_time == 45.0
        assert suggestion.viral_score == 85
    
    def test_clip_suggestion_validation(self):
        """Test ClipSuggestion validation."""
        from domain import ClipSuggestion
        from pydantic import ValidationError
        
        # Score should be 0-100
        with pytest.raises(ValidationError):
            ClipSuggestion(
                start_time=10.0,
                end_time=45.0,
                viral_score=150,  # Invalid
                hook_description="Test",
                trigger_reason="Test",
                transcript="Test"
            )
    
    def test_processing_context(self):
        """Test ProcessingContext model."""
        from domain import ProcessingContext, ProcessingStatus
        
        ctx = ProcessingContext(
            video_id="test123",
            url="https://youtube.com/watch?v=test123"
        )
        
        assert ctx.status == ProcessingStatus.PENDING
        assert ctx.current_stage == 0
        assert ctx.progress_percent() == 0.0


class TestExceptions:
    """Tests for custom exceptions."""
    
    def test_clipper_error(self):
        """Test base ClipperError."""
        from domain.exceptions import ClipperError
        
        error = ClipperError("Internal error", "User-friendly message")
        
        assert str(error) == "Internal error"
        assert error.user_message == "User-friendly message"
    
    def test_invalid_url_error(self):
        """Test InvalidURLError."""
        from domain.exceptions import InvalidURLError
        
        error = InvalidURLError("bad-url")
        
        assert "bad-url" in str(error)
        assert "valid YouTube" in error.user_message


class TestYouTubeAdapter:
    """Tests for YouTube adapter."""
    
    def test_validate_url_standard(self):
        """Test standard YouTube URL validation."""
        from infrastructure.tube import youtube_adapter
        
        video_id = youtube_adapter.validate_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        assert video_id == "dQw4w9WgXcQ"
    
    def test_validate_url_short(self):
        """Test youtu.be URL validation."""
        from infrastructure.tube import youtube_adapter
        
        video_id = youtube_adapter.validate_url("https://youtu.be/dQw4w9WgXcQ")
        assert video_id == "dQw4w9WgXcQ"
    
    def test_validate_url_shorts(self):
        """Test YouTube Shorts URL validation."""
        from infrastructure.tube import youtube_adapter
        
        video_id = youtube_adapter.validate_url("https://youtube.com/shorts/dQw4w9WgXcQ")
        assert video_id == "dQw4w9WgXcQ"
    
    def test_validate_url_invalid(self):
        """Test invalid URL rejection."""
        from infrastructure.tube import youtube_adapter
        from domain.exceptions import InvalidURLError
        
        with pytest.raises(InvalidURLError):
            youtube_adapter.validate_url("https://example.com/not-youtube")


class TestSubtitleGenerator:
    """Tests for subtitle generation."""
    
    def test_available_styles(self):
        """Test that all 10 styles are available."""
        from infrastructure.media import subtitle_generator, STYLE_TEMPLATES
        
        expected_styles = [
            "karaoke", "deep_diver", "pod_p", "popline", "seamless_bounce",
            "beasty", "youshaei", "mozi", "glitch_infinite", "baby_earthquake",
            "modern_tiktok"
        ]
        
        for style in expected_styles:
            assert style in STYLE_TEMPLATES
        
        assert len(subtitle_generator.available_styles) == 11
    
    def test_create_ass_file(self, tmp_path):
        """Test ASS file creation."""
        from infrastructure.media import subtitle_generator, SubtitleSegment
        
        segments = [
            SubtitleSegment(text="Hello World", start_ms=0, end_ms=2000),
            SubtitleSegment(text="Test Caption", start_ms=2000, end_ms=4000),
        ]
        
        output_path = str(tmp_path / "test.ass")
        result = subtitle_generator.create_ass_file(
            segments=segments,
            output_path=output_path,
            style_name="modern_tiktok"
        )
        
        assert Path(result).exists()
        content = Path(result).read_text()
        assert "Hello World" in content or "HELLO WORLD" in content


class TestEventBus:
    """Tests for event bus."""
    
    def test_emit_and_subscribe(self):
        """Test event emission and subscription."""
        from shared.events import EventBus, EventType
        
        bus = EventBus()
        received = []
        
        def handler(event):
            received.append(event)
        
        bus.subscribe(EventType.STAGE_START, handler)
        bus.emit(EventType.STAGE_START, "test", "Test message")
        
        assert len(received) == 1
        assert received[0].stage == "test"
        assert received[0].message == "Test message"
    
    def test_event_history(self):
        """Test event history tracking."""
        from shared.events import EventBus, EventType
        
        bus = EventBus()
        bus.emit(EventType.STAGE_START, "stage1", "Starting")
        bus.emit(EventType.STAGE_COMPLETE, "stage1", "Done")
        
        history = bus.get_history()
        assert len(history) == 2
        
        bus.clear_history()
        assert len(bus.get_history()) == 0


class TestSettings:
    """Tests for configuration."""
    
    def test_default_settings(self):
        """Test default settings values."""
        from shared.config import Settings
        
        settings = Settings()
        
        assert settings.app_name == "AI Viral Clipper"
        assert settings.video_quality == 1080
        assert settings.whisper_model == "base"


class TestKalmanSmoother:
    """Tests for Kalman smoothing."""
    
    def test_smoothing(self):
        """Test Kalman filter smoothing."""
        from infrastructure.media.trackers import KalmanSmoother
        
        smoother = KalmanSmoother()
        
        # Simulate noisy measurements
        measurements = [0.5, 0.55, 0.45, 0.52, 0.48, 0.51]
        smoothed = [smoother.update(m) for m in measurements]
        
        # Smoothed values should be less variable
        assert all(0.4 < s < 0.6 for s in smoothed)
    
    def test_reset(self):
        """Test smoother reset."""
        from infrastructure.media.trackers import KalmanSmoother
        
        smoother = KalmanSmoother()
        smoother.update(0.8)
        smoother.reset(0.5)
        
        assert smoother.estimate == 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
