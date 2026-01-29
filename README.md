# TurboScribe - Social Media Video Transcription Tool

A web-based tool for transcribing audio from social media videos (YouTube, Instagram, TikTok, Facebook) using OpenAI Whisper API.

## Features

- **Multi-Platform Support**: YouTube, Instagram Reels, TikTok, Facebook videos
- **High-Accuracy Transcription**: Powered by OpenAI Whisper API
- **Bilingual Support**: English and Thai languages with auto-detection
- **Simple Interface**: Clean, minimal UI with copy-to-clipboard and download functionality
- **Dark/Light Mode**: Built-in theme switching
- **Mobile Responsive**: Works on all devices

## Tech Stack

### Frontend
- Next.js 14+ (App Router)
- TypeScript
- Tailwind CSS + shadcn/ui
- React Query for state management
- Axios for API communication

### Backend
- FastAPI (Python 3.11+)
- Celery + Redis for job queue
- yt-dlp for video/audio extraction
- FFmpeg for audio processing
- OpenAI Whisper API

## Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **FFmpeg** (for audio processing)
- **Redis** (for job queue)
- **Docker** and Docker Compose (optional, for containerized setup)
- **OpenAI API Key** (for Whisper transcription)

## Installation

### Option 1: Local Development (Without Docker)

#### 1. Clone the repository
```bash
git clone <repository-url>
cd Turboscribe
```

#### 2. Install FFmpeg
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows (using chocolatey)
choco install ffmpeg
```

#### 3. Install and start Redis
```bash
# macOS
brew install redis
brew services start redis

# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# Windows (using chocolatey)
choco install redis-64
redis-server
```

#### 4. Set up Backend
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env

# Edit .env and add your OpenAI API key
nano .env  # or use any text editor
```

#### 5. Set up Frontend
```bash
cd frontend

# Install dependencies
npm install

# Copy environment variables
cp .env.local.example .env.local
```

#### 6. Run the application
Open 3 terminal windows:

**Terminal 1 - Backend API:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Celery Worker:**
```bash
cd backend
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

Access the application at: http://localhost:3000

### Option 2: Docker Development Setup

#### 1. Copy environment variables
```bash
# Backend
cp backend/.env.example backend/.env
# Edit backend/.env and add your OpenAI API key

# Frontend
cp frontend/.env.local.example frontend/.env.local
```

#### 2. Start all services
```bash
cd docker
docker-compose up -d
```

This will start:
- Redis on port 6379
- Backend API on port 8000
- Celery worker
- Frontend on port 3000

#### 3. View logs
```bash
docker-compose logs -f
```

#### 4. Stop services
```bash
docker-compose down
```

## API Endpoints

### POST /api/v1/transcribe
Submit a video URL for transcription.

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=...",
  "language": "auto",
  "include_timestamps": false
}
```

**Response:**
```json
{
  "job_id": "uuid-string",
  "status": "queued",
  "message": "Transcription job created"
}
```

### GET /api/v1/status/:jobId
Check the status of a transcription job.

**Response:**
```json
{
  "job_id": "uuid-string",
  "status": "processing",
  "progress": 45,
  "message": "Extracting audio..."
}
```

### GET /api/v1/result/:jobId
Retrieve the completed transcription.

**Response:**
```json
{
  "job_id": "uuid-string",
  "status": "completed",
  "transcription": "Full text transcription...",
  "detected_language": "en",
  "duration": 123.45
}
```

## Usage

1. Open the application in your browser (http://localhost:3000)
2. Paste a video URL from YouTube, Instagram, TikTok, or Facebook
3. Select language (auto-detect, English, or Thai)
4. Click "Transcribe"
5. Wait for the transcription to complete
6. Copy to clipboard or download as .txt file

## Supported Platforms

| Platform | Content Types | URL Patterns |
|----------|---------------|--------------|
| YouTube | Videos, Shorts | youtube.com/watch, youtu.be/, youtube.com/shorts/ |
| Instagram | Reels, Videos | instagram.com/reel/, instagram.com/p/ |
| TikTok | Videos | tiktok.com/@user/video/ |
| Facebook | Reels, Videos | facebook.com/reel/, facebook.com/watch/, fb.watch/ |

## Development

### Backend Development
```bash
cd backend

# Run tests
pytest

# Code formatting
black .
ruff check .

# Type checking
mypy .
```

### Frontend Development
```bash
cd frontend

# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## Environment Variables

### Backend (.env)
```env
OPENAI_API_KEY=sk-your-api-key
REDIS_HOST=localhost
REDIS_PORT=6379
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
TEMP_DIR=/tmp/turboscribe
MAX_VIDEO_LENGTH=1800
RATE_LIMIT_PER_MINUTE=10
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=TurboScribe
```

## Troubleshooting

### FFmpeg not found
Make sure FFmpeg is installed and available in your PATH:
```bash
ffmpeg -version
```

### Redis connection error
Ensure Redis is running:
```bash
redis-cli ping
# Should return: PONG
```

### OpenAI API errors
- Verify your API key is correct in `.env`
- Check your OpenAI account has credits
- Ensure your API key has Whisper API access

### yt-dlp extraction errors
- Update yt-dlp to the latest version: `pip install -U yt-dlp`
- Some videos may be private or region-restricted

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Your License Here]

## Support

For issues and questions, please open an issue on GitHub.
