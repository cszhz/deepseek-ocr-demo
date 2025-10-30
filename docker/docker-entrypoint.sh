#!/bin/bash
set -e

echo "=========================================="
echo "🚀 Starting DeepSeek-OCR Application"
echo "=========================================="

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p /app/storage/uploads
mkdir -p /app/logs
mkdir -p /app/models
mkdir -p /var/log/supervisor
mkdir -p /var/log/nginx

# Initialize database
echo "🗄️  Initializing database..."
cd /app
python -c "
from app.db.database import engine, Base
Base.metadata.create_all(bind=engine)
print('✅ Database initialized')
"

# Check if models are available
if [ "$USE_MOCK_OCR" = "False" ]; then
    echo "🔍 Checking OCR models..."
    if [ ! -d "/app/models/models--deepseek-ai--DeepSeek-OCR" ]; then
        echo "⚠️  Warning: DeepSeek-OCR model not found in /app/models"
        echo "   The application will attempt to download the model on first use."
        echo "   This may take some time depending on your internet connection."
    else
        echo "✅ DeepSeek-OCR model found"
    fi
else
    echo "🎭 Running in MOCK mode (USE_MOCK_OCR=True)"
fi

# Test backend connectivity
echo "🔧 Testing backend configuration..."
python -c "
from app.config import settings
print(f'✅ App: {settings.APP_NAME}')
print(f'✅ Version: {settings.VERSION}')
print(f'✅ Host: {settings.HOST}:{settings.PORT}')
print(f'✅ Mock OCR: {settings.USE_MOCK_OCR}')
"

# Configure nginx
echo "🌐 Configuring nginx..."
if [ ! -f /etc/nginx/sites-available/default ]; then
    echo "⚠️  Warning: nginx configuration not found"
fi

echo "=========================================="
echo "✅ Initialization complete"
echo "=========================================="
echo ""
echo "📍 Application will be available at:"
echo "   - Frontend: http://localhost:8080"
echo "   - Backend API: http://localhost:8080/api"
echo "   - API Docs: http://localhost:8080/api/docs"
echo "   - Health: http://localhost:8080/api/v1/health"
echo ""
echo "🔍 Logs location:"
echo "   - Backend: /app/logs/backend.*.log"
echo "   - Nginx: /var/log/nginx/*.log"
echo "   - Supervisor: /var/log/supervisor/supervisord.log"
echo ""

# Execute the main command
exec "$@"
