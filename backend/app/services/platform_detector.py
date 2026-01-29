"""
Platform detection service to identify video source from URL.
"""
import re
from typing import Optional
from app.models.schemas import PlatformEnum


class PlatformDetector:
    """Detect video platform from URL patterns."""

    # URL pattern regex for each platform
    PATTERNS = {
        PlatformEnum.YOUTUBE: [
            r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=[\w-]+',
            r'(?:https?://)?(?:www\.)?youtu\.be/[\w-]+',
            r'(?:https?://)?(?:www\.)?youtube\.com/shorts/[\w-]+',
            r'(?:https?://)?(?:www\.)?m\.youtube\.com/watch\?v=[\w-]+',
        ],
        PlatformEnum.INSTAGRAM: [
            r'(?:https?://)?(?:www\.)?instagram\.com/reel/[\w-]+',
            r'(?:https?://)?(?:www\.)?instagram\.com/p/[\w-]+',
            r'(?:https?://)?(?:www\.)?instagram\.com/tv/[\w-]+',
        ],
        PlatformEnum.TIKTOK: [
            r'(?:https?://)?(?:www\.)?tiktok\.com/@[\w.-]+/video/\d+',
            r'(?:https?://)?(?:www\.)?vm\.tiktok\.com/[\w-]+',
            r'(?:https?://)?(?:www\.)?vt\.tiktok\.com/[\w-]+',
        ],
        PlatformEnum.FACEBOOK: [
            r'(?:https?://)?(?:www\.)?facebook\.com/reel/\d+',
            r'(?:https?://)?(?:www\.)?facebook\.com/watch/?\?v=\d+',
            r'(?:https?://)?(?:www\.)?fb\.watch/[\w-]+',
            r'(?:https?://)?(?:www\.)?facebook\.com/[\w.-]+/videos/\d+',
        ],
    }

    @classmethod
    def detect_platform(cls, url: str) -> PlatformEnum:
        """
        Detect the platform from a given URL.

        Args:
            url: Video URL to analyze

        Returns:
            PlatformEnum indicating the detected platform
        """
        url = url.strip()

        # Check each platform's patterns
        for platform, patterns in cls.PATTERNS.items():
            for pattern in patterns:
                if re.match(pattern, url, re.IGNORECASE):
                    return platform

        return PlatformEnum.UNKNOWN

    @classmethod
    def is_valid_url(cls, url: str) -> bool:
        """
        Check if URL is from a supported platform.

        Args:
            url: URL to validate

        Returns:
            True if URL is from a supported platform, False otherwise
        """
        platform = cls.detect_platform(url)
        return platform != PlatformEnum.UNKNOWN

    @classmethod
    def get_platform_name(cls, platform: PlatformEnum) -> str:
        """
        Get human-readable platform name.

        Args:
            platform: PlatformEnum value

        Returns:
            Human-readable platform name
        """
        platform_names = {
            PlatformEnum.YOUTUBE: "YouTube",
            PlatformEnum.INSTAGRAM: "Instagram",
            PlatformEnum.TIKTOK: "TikTok",
            PlatformEnum.FACEBOOK: "Facebook",
            PlatformEnum.UNKNOWN: "Unknown",
        }
        return platform_names.get(platform, "Unknown")
