#!/bin/bash
# Run all tests

echo "🧪 Running tests..."

# Set PYTHONPATH
export PYTHONPATH=$(pwd):$PYTHONPATH

# Run pytest
pytest -v --tb=short

echo "✅ Tests completed!"
