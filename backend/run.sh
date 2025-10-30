#!/bin/bash
# Start the FastAPI application

echo "🚀 Starting DeepSeek-OCR API..."

# Set PYTHONPATH
export PYTHONPATH=$(pwd):$PYTHONPATH

# Start uvicorn
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
