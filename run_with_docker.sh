#!/bin/bash

# TurboScribe - Docker Run Script
# This script starts all services using Docker

set -e  # Exit on error

echo "=========================================="
echo "TurboScribe - Starting with Docker"
echo "=========================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo ""
    echo "❌ Docker is not running!"
    echo ""
    echo "Please start Docker Desktop and try again:"
    echo "  1. Open Docker Desktop application"
    echo "  2. Wait for it to start (whale icon in menu bar)"
    echo "  3. Run this script again"
    echo ""
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Navigate to docker directory
cd "$(dirname "$0")/docker"

echo "🚀 Starting services (Redis, Backend API, Celery Worker)..."
docker-compose up -d redis backend celery

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 5

echo ""
echo "✅ Services started successfully!"
echo ""
echo "📊 Service URLs:"
echo "   Backend API:      http://localhost:8000"
echo "   API Docs:         http://localhost:8000/docs"
echo "   Health Check:     http://localhost:8000/health"
echo ""
echo "📋 View logs:"
echo "   docker-compose logs -f backend celery"
echo ""
echo "🛑 Stop services:"
echo "   cd docker && docker-compose down"
echo ""
echo "=========================================="
echo "🎉 Ready to test! Run the test script:"
echo "=========================================="
echo ""
echo "cd backend"
echo "source venv/bin/activate"
echo "python test_full_flow.py"
echo ""
