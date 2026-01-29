#!/bin/bash

# TurboScribe - Start Complete Application
# This script starts both backend and frontend

set -e

echo "==========================================="
echo "🚀 Starting TurboScribe"
echo "==========================================="
echo ""

# Check Docker
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

# Start backend services
echo "1️⃣  Starting backend services (Redis, FastAPI, Celery)..."
cd "$(dirname "$0")/docker"
docker-compose up -d redis backend celery

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 5

# Check if services are healthy
if docker ps | grep turboscribe-backend > /dev/null; then
    echo "✅ Backend services running"
else
    echo "❌ Backend services failed to start"
    exit 1
fi

echo ""
echo "2️⃣  Starting frontend..."
cd "$(dirname "$0")/frontend"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

echo ""
echo "🌐 Starting Next.js development server..."
echo ""
npm run dev &
FRONTEND_PID=$!

echo ""
echo "==========================================="
echo "✅ TurboScribe is running!"
echo "==========================================="
echo ""
echo "📊 Services:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "🎉 Open http://localhost:3000 in your browser!"
echo ""
echo "To stop:"
echo "   Press Ctrl+C to stop frontend"
echo "   Run: cd docker && docker-compose down"
echo ""
echo "==========================================="
echo ""

# Wait for frontend
wait $FRONTEND_PID
