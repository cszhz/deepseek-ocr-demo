#!/bin/bash
# One-command deployment script for DeepSeek-OCR

set -e

echo "=========================================="
echo "🚀 DeepSeek-OCR - One Command Deployment"
echo "=========================================="
echo ""

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Step 1: Build the image
echo "📦 Step 1/3: Building Docker image..."
echo ""
if [ -f "./docker/build.sh" ]; then
    ./docker/build.sh
else
    docker build -t deepseek-ocr:latest .
fi

echo ""

# Step 2: Prepare environment
echo "📁 Step 2/3: Preparing environment..."
mkdir -p backend/storage/uploads
mkdir -p backend/logs
mkdir -p backend/models
echo "✅ Directories created"
echo ""

# Step 3: Run the container
echo "🚀 Step 3/3: Starting container..."
echo ""
if [ -f "./docker/run.sh" ]; then
    ./docker/run.sh
else
    docker run -d \
        --name deepseek-ocr-app \
        -p 8080:8080 \
        -p 8000:8000 \
        -v "${PROJECT_DIR}/backend/storage:/app/storage" \
        -v "${PROJECT_DIR}/backend/logs:/app/logs" \
        -v "${PROJECT_DIR}/backend/models:/app/models" \
        deepseek-ocr:latest
fi

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo ""
echo "🎉 Your DeepSeek-OCR application is now running!"
echo ""
echo "📍 Access the application:"
echo "   🌐 Frontend:  http://localhost:8080"
echo "   📡 API:       http://localhost:8080/api"
echo "   📖 API Docs:  http://localhost:8080/api/docs"
echo ""
echo "🔍 Check status:"
echo "   docker ps -a | grep deepseek-ocr"
echo ""
echo "📋 View logs:"
echo "   docker logs -f deepseek-ocr-app"
echo ""
echo "⏹️  Stop the application:"
echo "   ./docker/stop.sh"
echo ""
