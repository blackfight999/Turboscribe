#!/bin/bash
cd /Users/ss/Desktop/Everything/Coding/Turboscribe/docker

echo "🚀 Starting TurboScribe services..."
docker-compose up -d redis backend celery

echo ""
echo "⏳ Waiting for services to initialize..."
sleep 10

echo ""
echo "✅ Services started! Testing the API..."
sleep 2

# Test the API
curl -s http://localhost:8000/health | python3 -m json.tool

echo ""
echo ""
echo "=========================================="
echo "✅ Backend is running!"
echo "=========================================="
echo ""
echo "Now run the transcription test:"
echo ""
echo "cd backend"
echo "source venv/bin/activate"
echo "python test_full_flow.py"
echo ""
