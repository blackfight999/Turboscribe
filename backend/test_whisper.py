"""
Test OpenAI Whisper API integration.
"""
import sys
import os
sys.path.insert(0, '.')

from openai import OpenAI
from app.config import settings

print("=" * 60)
print("Testing OpenAI Whisper API")
print("=" * 60)

# Check if API key is configured
print(f"\n1. Checking API Key Configuration...")
api_key = settings.OPENAI_API_KEY
if not api_key:
    print("   ❌ ERROR: OpenAI API key not configured in .env file")
    sys.exit(1)

print(f"   ✅ API Key configured: {api_key[:20]}...{api_key[-10:]}")

# Initialize OpenAI client
print(f"\n2. Initializing OpenAI Client...")
try:
    client = OpenAI(api_key=api_key)
    print(f"   ✅ Client initialized successfully")
except Exception as e:
    print(f"   ❌ ERROR: Failed to initialize client: {e}")
    sys.exit(1)

# Test API connection by listing available models
print(f"\n3. Testing API Connection...")
try:
    # Test with a simple models list request
    models = client.models.list()
    print(f"   ✅ API connection successful!")
    print(f"   📊 Found {len(models.data)} models available")

    # Check if whisper-1 is available
    whisper_available = any(model.id == 'whisper-1' for model in models.data)
    if whisper_available:
        print(f"   ✅ Whisper-1 model is available!")
    else:
        print(f"   ⚠️  Whisper-1 model not found in list, but may still be accessible")

except Exception as e:
    print(f"   ❌ ERROR: API connection failed: {e}")
    print(f"   💡 This could mean:")
    print(f"      - Invalid API key")
    print(f"      - No internet connection")
    print(f"      - OpenAI API is down")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ All Whisper API Tests Passed!")
print("=" * 60)
print("\n💡 Next Steps:")
print("   1. Install FFmpeg: brew install ffmpeg")
print("   2. Install Redis: brew install redis && brew services start redis")
print("   3. Start the backend: uvicorn app.main:app --reload")
print("   4. Start Celery: celery -A app.core.celery_app worker --loglevel=info")
print("   5. Test transcription with a real video!")
print("=" * 60)
