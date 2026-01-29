"""
Quick test script for backend services.
"""
import sys
sys.path.insert(0, '.')

from app.services.platform_detector import PlatformDetector

# Test URLs
test_urls = {
    "YouTube (regular)": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "YouTube (short)": "https://youtu.be/dQw4w9WgXcQ",
    "YouTube (shorts)": "https://www.youtube.com/shorts/abc123",
    "Instagram (reel)": "https://www.instagram.com/reel/abc123/",
    "Instagram (post)": "https://www.instagram.com/p/abc123/",
    "TikTok": "https://www.tiktok.com/@user/video/1234567890",
    "Facebook (reel)": "https://www.facebook.com/reel/123456",
    "Facebook (watch)": "https://www.facebook.com/watch/?v=123456",
    "Invalid URL": "https://example.com/video",
}

print("=" * 60)
print("Testing Platform Detection Service")
print("=" * 60)

for name, url in test_urls.items():
    platform = PlatformDetector.detect_platform(url)
    is_valid = PlatformDetector.is_valid_url(url)
    platform_name = PlatformDetector.get_platform_name(platform)

    print(f"\n{name}:")
    print(f"  URL: {url}")
    print(f"  Platform: {platform.value} ({platform_name})")
    print(f"  Valid: {is_valid}")

print("\n" + "=" * 60)
print("Platform Detection Tests Complete!")
print("=" * 60)
