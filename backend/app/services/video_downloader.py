"""
Video downloader service using yt-dlp.
"""
import os
import uuid
from typing import Dict, Optional
import yt_dlp

from app.config import settings
from app.services.platform_detector import PlatformDetector


class VideoDownloadError(Exception):
    """Custom exception for video download errors."""
    pass


class VideoDownloader:
    """Download and extract audio from video URLs using yt-dlp."""

    def __init__(self):
        """Initialize video downloader."""
        # Ensure temp directory exists
        os.makedirs(settings.TEMP_DIR, exist_ok=True)

    def download_audio(self, url: str) -> Dict[str, any]:
        """
        Download and extract audio from video URL.

        Args:
            url: Video URL to download

        Returns:
            Dict containing audio file path, duration, and metadata

        Raises:
            VideoDownloadError: If download fails
        """
        # Detect platform
        platform = PlatformDetector.detect_platform(url)

        # Generate unique filename
        file_id = str(uuid.uuid4())
        output_path = os.path.join(settings.TEMP_DIR, f"{file_id}.%(ext)s")

        # yt-dlp options
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_path,
            'quiet': False,
            'no_warnings': False,
            'extract_flat': False,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '64',
            }],
            # Add cookies support for better compatibility
            'cookiefile': None,
            # Additional options for social media platforms
            'nocheckcertificate': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Referer': 'https://www.google.com/',
            },
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web'],
                    'skip': ['dash', 'hls'],
                }
            },
            'socket_timeout': 30,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract info without downloading first (to get metadata)
                info = ydl.extract_info(url, download=False)

                # Check video length
                duration = info.get('duration', 0)
                if duration > settings.MAX_VIDEO_LENGTH:
                    raise VideoDownloadError(
                        f"Video too long: {duration}s (max: {settings.MAX_VIDEO_LENGTH}s)"
                    )

                # Download the audio
                ydl.download([url])

                # Get the actual downloaded file path (with .mp3 extension)
                audio_path = os.path.join(settings.TEMP_DIR, f"{file_id}.mp3")

                return {
                    'audio_path': audio_path,
                    'duration': duration,
                    'title': info.get('title', 'Unknown'),
                    'platform': platform.value,
                    'file_id': file_id,
                }

        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            if 'private' in error_msg.lower() or 'unavailable' in error_msg.lower():
                raise VideoDownloadError(
                    "Video is private or unavailable"
                )
            elif 'age' in error_msg.lower():
                raise VideoDownloadError(
                    "Age-restricted video cannot be downloaded"
                )
            else:
                raise VideoDownloadError(f"Download failed: {error_msg}")

        except Exception as e:
            raise VideoDownloadError(f"Unexpected error during download: {str(e)}")

    def get_video_info(self, url: str) -> Dict[str, any]:
        """
        Get video metadata without downloading.

        Args:
            url: Video URL

        Returns:
            Dict containing video metadata

        Raises:
            VideoDownloadError: If info extraction fails
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                platform = PlatformDetector.detect_platform(url)

                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'uploader': info.get('uploader', 'Unknown'),
                    'platform': platform.value,
                }
        except Exception as e:
            raise VideoDownloadError(f"Failed to extract video info: {str(e)}")
