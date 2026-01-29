"""
End-to-end test for complete transcription flow.
Run this after installing FFmpeg and Redis.
"""
import sys
import time
import requests
import json

print("=" * 70)
print("TurboScribe - End-to-End Transcription Test")
print("=" * 70)

# Configuration
API_BASE_URL = "http://localhost:8000"
TEST_VIDEO_URL = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # Short video

print(f"\n📋 Test Configuration:")
print(f"   API URL: {API_BASE_URL}")
print(f"   Test Video: {TEST_VIDEO_URL}")

# Step 1: Check API Health
print(f"\n1️⃣  Checking API Health...")
try:
    response = requests.get(f"{API_BASE_URL}/health")
    if response.status_code == 200:
        print(f"   ✅ API is healthy: {response.json()}")
    else:
        print(f"   ❌ API health check failed: {response.status_code}")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ Cannot connect to API: {e}")
    print(f"   💡 Make sure the backend is running:")
    print(f"      cd backend && uvicorn app.main:app --reload")
    sys.exit(1)

# Step 2: Submit Transcription Job
print(f"\n2️⃣  Submitting transcription job...")
try:
    payload = {
        "url": TEST_VIDEO_URL,
        "language": "en",
        "include_timestamps": False
    }
    response = requests.post(
        f"{API_BASE_URL}/api/v1/transcription/transcribe",
        json=payload
    )

    if response.status_code == 202:
        result = response.json()
        job_id = result["job_id"]
        print(f"   ✅ Job created successfully!")
        print(f"   📝 Job ID: {job_id}")
        print(f"   📊 Status: {result['status']}")
    else:
        print(f"   ❌ Job submission failed: {response.status_code}")
        print(f"   Response: {response.text}")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ Error submitting job: {e}")
    sys.exit(1)

# Step 3: Poll Job Status
print(f"\n3️⃣  Monitoring job progress...")
max_wait_time = 300  # 5 minutes
poll_interval = 3    # 3 seconds
elapsed_time = 0

while elapsed_time < max_wait_time:
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/v1/transcription/status/{job_id}"
        )

        if response.status_code == 200:
            status_data = response.json()
            current_status = status_data["status"]
            progress = status_data["progress"]
            message = status_data["message"]

            # Print progress update
            bar_length = 30
            filled_length = int(bar_length * progress // 100)
            bar = '█' * filled_length + '-' * (bar_length - filled_length)
            print(f"\r   [{bar}] {progress}% - {message}", end='', flush=True)

            # Check if completed
            if current_status == "completed":
                print()  # New line
                print(f"   ✅ Job completed!")
                break
            elif current_status == "failed":
                print()  # New line
                print(f"   ❌ Job failed: {message}")
                sys.exit(1)

        else:
            print(f"\n   ❌ Status check failed: {response.status_code}")
            sys.exit(1)

    except Exception as e:
        print(f"\n   ❌ Error checking status: {e}")
        sys.exit(1)

    time.sleep(poll_interval)
    elapsed_time += poll_interval
else:
    print(f"\n   ⏰ Timeout: Job did not complete in {max_wait_time} seconds")
    sys.exit(1)

# Step 4: Retrieve Result
print(f"\n4️⃣  Retrieving transcription result...")
try:
    response = requests.get(
        f"{API_BASE_URL}/api/v1/transcription/result/{job_id}"
    )

    if response.status_code == 200:
        result_data = response.json()
        transcription = result_data.get("transcription", "")
        detected_language = result_data.get("detected_language", "unknown")
        duration = result_data.get("duration", 0)
        platform = result_data.get("platform", "unknown")

        print(f"   ✅ Result retrieved successfully!")
        print(f"\n📊 Transcription Details:")
        print(f"   Platform: {platform}")
        print(f"   Language: {detected_language}")
        print(f"   Duration: {duration:.2f} seconds")
        print(f"\n📝 Transcription:")
        print(f"   {'-' * 66}")
        print(f"   {transcription}")
        print(f"   {'-' * 66}")

    else:
        print(f"   ❌ Failed to retrieve result: {response.status_code}")
        print(f"   Response: {response.text}")
        sys.exit(1)

except Exception as e:
    print(f"   ❌ Error retrieving result: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("✅ End-to-End Test Completed Successfully!")
print("=" * 70)
print("\n🎉 Your TurboScribe backend is fully functional!")
print("   All services are working correctly:")
print("   • Platform detection")
print("   • Video download (yt-dlp)")
print("   • Audio extraction (FFmpeg)")
print("   • Transcription (OpenAI Whisper)")
print("   • Job queue (Celery + Redis)")
print("=" * 70)
