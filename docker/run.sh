#!/bin/bash
# Run DeepSeek-OCR Docker container

set -e

echo "=========================================="
echo "🚀 Starting DeepSeek-OCR Container"
echo "=========================================="

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Container settings
CONTAINER_NAME="deepseek-ocr-app"
IMAGE_NAME="deepseek-ocr:latest"
HTTP_PORT="8080"
API_PORT="8000"

# Parse arguments
DETACHED="-d"

while [[ $# -gt 0 ]]; do
    case $1 in
        --foreground)
            DETACHED=""
            shift
            ;;
        --port)
            HTTP_PORT="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--foreground] [--port PORT]"
            exit 1
            ;;
    esac
done

# Check if image exists
if ! docker images "${IMAGE_NAME}" | grep -q "deepseek-ocr"; then
    echo "❌ Error: Image ${IMAGE_NAME} not found"
    echo "Please build the image first:"
    echo "   ./docker/build.sh"
    exit 1
fi

# Stop and remove existing container if it exists
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "🛑 Stopping existing container..."
    docker stop "${CONTAINER_NAME}" >/dev/null 2>&1 || true
    echo "🗑️  Removing existing container..."
    docker rm "${CONTAINER_NAME}" >/dev/null 2>&1 || true
fi

# Create necessary directories for volumes
echo "📁 Ensuring volume directories exist..."
mkdir -p "${PROJECT_DIR}/backend/storage/uploads"
mkdir -p "${PROJECT_DIR}/backend/logs"
mkdir -p "${PROJECT_DIR}/backend/models"

# Run the container
echo "🚀 Starting container..."
docker run ${DETACHED} --gpus all \
    --name "${CONTAINER_NAME}" \
    -p "${HTTP_PORT}:8080" \
    -p "${API_PORT}:8000" \
    -v "${PROJECT_DIR}/backend/storage:/app/storage" \
    -v "${PROJECT_DIR}/backend/logs:/app/logs" \
    -v "${PROJECT_DIR}/backend/models:/app/models" \
    -v "${PROJECT_DIR}/backend/ocr.db:/app/ocr.db" \
    -e DEBUG=False \
    -e USE_MOCK_OCR=False \
    "${IMAGE_NAME}"

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ Container started successfully!"
    echo "=========================================="
    echo ""
    echo "📍 Application URLs:"
    echo "   - Frontend:  http://localhost:${HTTP_PORT}"
    echo "   - API:       http://localhost:${HTTP_PORT}/api"
    echo "   - API Docs:  http://localhost:${HTTP_PORT}/api/docs"
    echo "   - Health:    http://localhost:${HTTP_PORT}/api/v1/health"
    echo ""
    echo "🔍 Useful commands:"
    echo "   View logs:     docker logs -f ${CONTAINER_NAME}"
    echo "   Stop:          docker stop ${CONTAINER_NAME}"
    echo "   Start:         docker start ${CONTAINER_NAME}"
    echo "   Remove:        docker rm -f ${CONTAINER_NAME}"
    echo "   Shell access:  docker exec -it ${CONTAINER_NAME} /bin/bash"
    echo ""

    if [ -n "$DETACHED" ]; then
        echo "Container is running in background (detached mode)"
        echo "Use 'docker logs -f ${CONTAINER_NAME}' to view logs"
    fi
else
    echo ""
    echo "❌ Failed to start container!"
    exit 1
fi
