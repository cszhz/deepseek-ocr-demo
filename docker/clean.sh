#!/bin/bash
# Clean up DeepSeek-OCR Docker resources

set -e

CONTAINER_NAME="deepseek-ocr-app"
IMAGE_NAME="deepseek-ocr"

echo "=========================================="
echo "🧹 Cleaning DeepSeek-OCR Docker Resources"
echo "=========================================="

# Stop and remove container
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "🛑 Stopping container..."
    docker stop "${CONTAINER_NAME}" >/dev/null 2>&1 || true
    echo "🗑️  Removing container..."
    docker rm "${CONTAINER_NAME}" >/dev/null 2>&1 || true
    echo "✅ Container removed"
else
    echo "ℹ️  Container not found"
fi

# Ask before removing image
echo ""
read -p "🗑️  Remove Docker image ${IMAGE_NAME}? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if docker images "${IMAGE_NAME}" | grep -q "${IMAGE_NAME}"; then
        echo "🗑️  Removing image..."
        docker rmi "${IMAGE_NAME}:latest" || true
        echo "✅ Image removed"
    else
        echo "ℹ️  Image not found"
    fi
fi

# Ask before removing volumes
echo ""
read -p "🗑️  Remove volumes (logs, uploads, database)? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "⚠️  This will delete all uploaded files, logs, and database!"
    read -p "Are you sure? Type 'yes' to confirm: " confirm
    if [[ "$confirm" == "yes" ]]; then
        SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
        PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

        echo "🗑️  Removing volumes..."
        rm -rf "${PROJECT_DIR}/backend/storage/uploads/"*
        rm -rf "${PROJECT_DIR}/backend/logs/"*.log
        rm -f "${PROJECT_DIR}/backend/ocr.db"
        echo "✅ Volumes cleaned"
    else
        echo "ℹ️  Skipped volume cleanup"
    fi
fi

echo ""
echo "=========================================="
echo "✅ Cleanup complete"
echo "=========================================="
