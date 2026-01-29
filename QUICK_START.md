# TurboScribe - Quick Start Guide

## ✅ What's Already Done

- ✅ Backend fully implemented and tested
- ✅ Platform detection working (YouTube, Instagram, TikTok, Facebook)
- ✅ OpenAI Whisper API key configured and verified
- ✅ Python dependencies installed
- ✅ FastAPI server tested successfully

## 📦 Install Missing Dependencies

You only need to install 2 system dependencies:

### 1. Install FFmpeg (for audio processing)

```bash
brew install ffmpeg

# Verify installation
ffmpeg -version
```

### 2. Install Redis (for job queue)

```bash
brew install redis

# Start Redis service
brew services start redis

# Verify Redis is running
redis-cli ping
# Should return: PONG
```

## 🚀 Run the Complete System

### Option 1: Manual Start (Recommended for Testing)

Open **3 terminal windows**:

#### Terminal 1: Start Backend API

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

#### Terminal 2: Start Celery Worker

```bash
cd backend
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

You should see:
```
[tasks]
  . app.tasks.transcription.transcribe_video

celery@hostname ready.
```

#### Terminal 3: Test the System

```bash
cd backend
source venv/bin/activate
python test_full_flow.py
```

This will:
1. ✅ Check API health
2. ✅ Submit a test video for transcription
3. ✅ Monitor progress in real-time
4. ✅ Display the final transcription

### Option 2: Docker (When Docker is Running)

```bash
# Start all services
cd docker
docker-compose up -d redis backend celery

# View logs
docker-compose logs -f backend celery

# Stop services
docker-compose down
```

## 🧪 Manual API Testing

### 1. Check API Health

```bash
curl http://localhost:8000/health
```

**Expected response:**
```json
{
    "status": "healthy",
    "service": "TurboScribe API"
}
```

### 2. Submit a Transcription Job

```bash
curl -X POST http://localhost:8000/api/v1/transcription/transcribe \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "language": "en"
  }'
```

**Expected response:**
```json
{
    "job_id": "uuid-string",
    "status": "queued",
    "message": "Transcription job created successfully"
}
```

### 3. Check Job Status

```bash
# Replace JOB_ID with the ID from step 2
curl http://localhost:8000/api/v1/transcription/status/JOB_ID
```

**Expected response:**
```json
{
    "job_id": "uuid-string",
    "status": "processing",
    "progress": 50,
    "message": "Transcribing audio with Whisper AI..."
}
```

### 4. Get Transcription Result

```bash
# When status is "completed"
curl http://localhost:8000/api/v1/transcription/result/JOB_ID
```

**Expected response:**
```json
{
    "job_id": "uuid-string",
    "status": "completed",
    "transcription": "The actual transcribed text...",
    "detected_language": "en",
    "duration": 123.45,
    "platform": "youtube"
}
```

## 📚 API Documentation

Once the backend is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test all endpoints.

## 🎯 Test with Different Platforms

### YouTube
```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "language": "auto"
}
```

### Instagram Reel
```json
{
  "url": "https://www.instagram.com/reel/ABC123/",
  "language": "auto"
}
```

### TikTok
```json
{
  "url": "https://www.tiktok.com/@user/video/1234567890",
  "language": "auto"
}
```

### Facebook
```json
{
  "url": "https://www.facebook.com/watch/?v=123456",
  "language": "auto"
}
```

## 🔧 Troubleshooting

### Issue: "Cannot connect to Redis"
**Solution:** Make sure Redis is running
```bash
brew services start redis
redis-cli ping  # Should return PONG
```

### Issue: "FFmpeg not found"
**Solution:** Install FFmpeg
```bash
brew install ffmpeg
ffmpeg -version  # Verify installation
```

### Issue: "OpenAI API error"
**Solution:** Check your API key in `backend/.env`
```bash
cat backend/.env | grep OPENAI_API_KEY
```

### Issue: "Video download failed"
**Solution:**
- Video might be private or age-restricted
- Try a different video
- Update yt-dlp: `pip install -U yt-dlp`

### Issue: "Celery worker not receiving tasks"
**Solution:**
1. Make sure Redis is running
2. Restart Celery worker
3. Check Celery logs for errors

## 📊 What Each Service Does

| Service | Purpose | Port |
|---------|---------|------|
| **FastAPI** | REST API server | 8000 |
| **Celery** | Background job processor | - |
| **Redis** | Job queue & caching | 6379 |

## 🎉 Success Indicators

When everything is working, you should see:

1. **Backend API**:
   - ✅ Server running on http://0.0.0.0:8000
   - ✅ `/health` endpoint returning healthy status

2. **Celery Worker**:
   - ✅ "celery@hostname ready" message
   - ✅ Tasks being received and processed

3. **Test Script**:
   - ✅ Progress bar showing transcription status
   - ✅ Final transcription text displayed

## 🚀 Next Steps

Once the backend is working:

1. **Complete the Frontend**: Build React components and integrate with API
2. **Add Features**: Implement download buttons, copy to clipboard, history
3. **Deploy**: Set up production environment on cloud hosting

---

**Need Help?** Check [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) for detailed status and architecture.
