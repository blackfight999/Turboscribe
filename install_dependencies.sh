#!/bin/bash

# TurboScribe - Install Dependencies Script
# This script installs Homebrew, FFmpeg, and Redis

set -e  # Exit on error

echo "=========================================="
echo "TurboScribe - Installing Dependencies"
echo "=========================================="
echo ""

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "📦 Homebrew not found. Installing Homebrew..."
    echo ""
    echo "This will install Homebrew (the package manager for macOS)"
    echo "Press Enter to continue or Ctrl+C to cancel..."
    read

    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

    echo ""
    echo "✅ Homebrew installed successfully!"
    echo ""
else
    echo "✅ Homebrew is already installed"
    echo ""
fi

# Install FFmpeg
echo "📦 Installing FFmpeg (for audio processing)..."
if ! command -v ffmpeg &> /dev/null; then
    brew install ffmpeg
    echo "✅ FFmpeg installed successfully!"
else
    echo "✅ FFmpeg is already installed"
fi
echo ""

# Install Redis
echo "📦 Installing Redis (for job queue)..."
if ! command -v redis-server &> /dev/null; then
    brew install redis
    echo "✅ Redis installed successfully!"
else
    echo "✅ Redis is already installed"
fi
echo ""

# Start Redis service
echo "🚀 Starting Redis service..."
brew services start redis
sleep 2

# Verify Redis is running
if redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis is running"
else
    echo "⚠️  Redis may not be running. Try: brew services start redis"
fi

echo ""
echo "=========================================="
echo "✅ All dependencies installed!"
echo "=========================================="
echo ""
echo "Installed:"
echo "  ✅ Homebrew"
echo "  ✅ FFmpeg    - $(ffmpeg -version 2>&1 | head -n1)"
echo "  ✅ Redis     - Running on port 6379"
echo ""
echo "=========================================="
echo "🎉 Ready to run! Start the services:"
echo "=========================================="
echo ""
echo "Terminal 1 - Backend API:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --reload"
echo ""
echo "Terminal 2 - Celery Worker:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  celery -A app.core.celery_app worker --loglevel=info"
echo ""
echo "Terminal 3 - Test it:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python test_full_flow.py"
echo ""
