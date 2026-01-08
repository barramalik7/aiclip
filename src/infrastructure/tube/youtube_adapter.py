"""
AI Viral Clipper - YouTube Adapter
Download videos and extract metadata via yt-dlp.
"""
import re
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

import yt_dlp

from domain import Video
from domain.exceptions import DownloadError, InvalidURLError
from shared import logger, settings


@dataclass  
class VideoMetadata:
    """Extracted video metadata."""
    id: str
    title: str
    channel: str
    duration: int
    thumbnail_url: str
    url: str


class YouTubeAdapter:
    """YouTube video downloading and metadata extraction."""
    
    # YouTube URL patterns
    URL_PATTERNS = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/shorts/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/live/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
    ]
    
    def __init__(self):
        self.download_dir = settings.temp_dir
    
    def validate_url(self, url: str) -> str:
        """
        Validate YouTube URL and extract video ID.
        
        Returns:
            Video ID if valid
            
        Raises:
            InvalidURLError: If URL is not a valid YouTube video
        """
        for pattern in self.URL_PATTERNS:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise InvalidURLError(url)
    
    def get_metadata(self, url: str) -> VideoMetadata:
        """
        Extract video metadata without downloading.
        
        Args:
            url: YouTube video URL
            
        Returns:
            VideoMetadata object
        """
        video_id = self.validate_url(url)
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        # CONN-005 FIX: Use centralized cookie path
        cookie_path = settings.cookies_path
        if cookie_path.exists():
            ydl_opts['cookiefile'] = str(cookie_path)
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return VideoMetadata(
                    id=video_id,
                    title=info.get('title', 'Unknown'),
                    channel=info.get('uploader', 'Unknown'),
                    duration=info.get('duration', 0),
                    thumbnail_url=info.get('thumbnail', ''),
                    url=url
                )
        except Exception as e:
            logger.error(f"Failed to get metadata: {e}")
            raise DownloadError(
                f"Cannot access video: {e}",
                "Could not access this video. It may be private or unavailable."
            )
    
    def download_video(
        self,
        url: str,
        quality: int = 1080,
        output_template: Optional[str] = None
    ) -> str:
        """
        Download video at specified quality.
        
        Args:
            url: YouTube video URL
            quality: Max video height (720, 1080, etc.)
            output_template: Custom output path template
            
        Returns:
            Path to downloaded video file
        """
        video_id = self.validate_url(url)
        
        # Ensure download directory exists
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        if output_template is None:
            output_template = str(self.download_dir / f"{video_id}.%(ext)s")
        
        # CRITICAL-003: Clean up any partial downloads from previous failures
        for partial in self.download_dir.glob(f"{video_id}*.part"):
            try:
                partial.unlink(missing_ok=True)
                logger.debug(f"Cleaned partial file: {partial}")
            except Exception:
                pass
        for partial in self.download_dir.glob(f"{video_id}*.ytdl"):
            try:
                partial.unlink(missing_ok=True)
            except Exception:
                pass
        
        ydl_opts = {
            'format': f'bestvideo[height<={quality}]+bestaudio/best[height<={quality}]',
            'outtmpl': output_template,
            'merge_output_format': 'mp4',
            'quiet': False,
            'no_warnings': False,
            'progress_hooks': [self._progress_hook],
        }

        # If cookies exist, use them and DO NOT impersonate mobile clients (which often don't support cookies/formats)
        # If no cookies, try to impersonate mobile clients to bypass basic 403s
        # CONN-005 FIX: Use centralized cookie path
        cookie_path = settings.cookies_path
        if cookie_path.exists():
            ydl_opts['cookiefile'] = str(cookie_path)
            logger.info("Using cookies.txt for authentication")
        else:
            logger.info("No cookies found, using client impersonation (Android/iOS)")
            ydl_opts['extractor_args'] = {
                'youtube': {
                    'player_client': ['android', 'ios'],
                }
            }
        
        try:
            logger.info(f"Downloading video: {video_id} at {quality}p")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                # Get the actual output filename
                if 'requested_downloads' in info:
                    output_path = info['requested_downloads'][0]['filepath']
                else:
                    output_path = str(self.download_dir / f"{video_id}.mp4")
                
                logger.info(f"Download complete: {output_path}")
                return output_path
                
        except Exception as e:
            logger.error(f"Download failed: {e}")
            raise DownloadError(
                f"Download failed: {e}",
                "Failed to download video. Please check the URL and try again."
            )
    
    def get_subtitles(
        self,
        url: str,
        lang: str = "en"
    ) -> Optional[str]:
        """
        Download existing subtitles/captions if available.
        
        Args:
            url: YouTube video URL
            lang: Language code (default: en)
            
        Returns:
            Path to subtitle file or None if not available
        """
        video_id = self.validate_url(url)
        
        self.download_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.download_dir / f"{video_id}.{lang}.vtt"
        
        ydl_opts = {
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': [lang],
            'subtitlesformat': 'vtt',
            'skip_download': True,
            'outtmpl': str(self.download_dir / video_id),
            'quiet': True,
        }
        
        # CONN-005 FIX: Use centralized cookie path
        cookie_path = settings.cookies_path
        if cookie_path.exists():
            ydl_opts['cookiefile'] = str(cookie_path)
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Check for downloaded subtitle file
            for suffix in [f'.{lang}.vtt', f'.{lang}.srt']:
                sub_path = self.download_dir / f"{video_id}{suffix}"
                if sub_path.exists():
                    logger.info(f"Found subtitles: {sub_path}")
                    return str(sub_path)
            
            logger.info("No subtitles available for this video")
            return None
            
        except Exception as e:
            logger.warning(f"Could not get subtitles: {e}")
            return None
    
    def _progress_hook(self, d: dict) -> None:
        """yt-dlp progress callback."""
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', 'N/A')
            speed = d.get('_speed_str', 'N/A')
            logger.debug(f"Download progress: {percent} at {speed}")
        elif d['status'] == 'finished':
            logger.info("Download finished, processing...")
    
    def to_domain_model(self, metadata: VideoMetadata, local_path: str) -> Video:
        """Convert metadata to domain Video model."""
        return Video(
            id=metadata.id,
            url=metadata.url,
            title=metadata.title,
            channel=metadata.channel,
            duration=metadata.duration,
            local_path=local_path,
            thumbnail_url=metadata.thumbnail_url
        )


# Singleton
youtube_adapter = YouTubeAdapter()
