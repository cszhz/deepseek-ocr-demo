#!/bin/bash
# Stop DeepSeek-OCR Docker container

set -e

CONTAINER_NAME="deepseek-ocr-app"

echo "=========================================="
echo "🛑 Stopping DeepSeek-OCR Container"
echo "=========================================="

# Check if container exists
if ! docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "⚠️  Container ${CONTAINER_NAME} not found"
    exit 0
fi

# Check if container is running
if docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "🛑 Stopping container..."
    docker stop "${CONTAINER_NAME}"
    echo "✅ Container stopped"
else
    echo "ℹ️  Container is not running"
fi

echo ""
echo "Container status:"
docker ps -a --filter "name=${CONTAINER_NAME}" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

docker rm ${CONTAINER_NAME}
