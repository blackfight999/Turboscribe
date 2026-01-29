#!/usr/bin/env python3
"""Quick test to submit a job and monitor it."""
import requests
import time
import json

API_URL = "http://localhost:8000"

print("Submitting job...")
response = requests.post(
    f"{API_URL}/api/v1/transcription/transcribe",
    json={"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "language": "en"}
)
print(f"Status: {response.status_code}")
result = response.json()
print(f"Response: {json.dumps(result, indent=2)}")

if response.status_code == 202:
    job_id = result["job_id"]
    print(f"\nJob ID: {job_id}")
    print("\nWaiting 5 seconds before checking status...")
    time.sleep(5)

    print("\nChecking status...")
    status_response = requests.get(f"{API_URL}/api/v1/transcription/status/{job_id}")
    print(f"Status check: {status_response.status_code}")
    print(f"Response: {json.dumps(status_response.json(), indent=2)}")
