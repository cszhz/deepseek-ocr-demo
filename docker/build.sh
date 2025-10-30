#!/bin/bash
# Build Docker image for DeepSeek-OCR application

set -e

echo "=========================================="
echo "🏗️  Building DeepSeek-OCR Docker Image"
echo "=========================================="

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Parse arguments
IMAGE_NAME="deepseek-ocr"
IMAGE_TAG="latest"
NO_CACHE=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --no-cache)
            NO_CACHE="--no-cache"
            shift
            ;;
        --tag)
            IMAGE_TAG="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--no-cache] [--tag TAG]"
            exit 1
            ;;
    esac
done

echo "📦 Image: ${IMAGE_NAME}:${IMAGE_TAG}"
echo ""

# Check if Dockerfile exists
if [ ! -f "Dockerfile" ]; then
    echo "❌ Error: Dockerfile not found in ${PROJECT_DIR}"
    exit 1
fi

# Build the image
echo "🔨 Building image..."
docker build \
    ${NO_CACHE} \
    -t "${IMAGE_NAME}:${IMAGE_TAG}" \
    -f Dockerfile \
    .

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ Build completed successfully!"
    echo "=========================================="
    echo ""
    echo "Image: ${IMAGE_NAME}:${IMAGE_TAG}"
    echo ""
    echo "📊 Image details:"
    docker images "${IMAGE_NAME}:${IMAGE_TAG}"
    echo ""
    echo "🚀 To run the container:"
    echo "   docker run -d -p 8080:8080 --name deepseek-ocr ${IMAGE_NAME}:${IMAGE_TAG}"
    echo ""
    echo "Or use docker-compose:"
    echo "   docker-compose up -d"
    echo ""
else
    echo ""
    echo "❌ Build failed!"
    exit 1
fi
