"""Application configuration"""

from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "DeepSeek-OCR API"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Database
    DATABASE_URL: str = "sqlite:///./ocr.db"  # SQLite for easy testing

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # Storage (local for MVP)
    STORAGE_TYPE: str = "local"  # local or minio
    UPLOAD_DIR: str = "./storage/uploads"
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "ocr-files"
    MINIO_SECURE: bool = False

    # OCR Model (mock for testing without GPU)
    MODEL_NAME: str = "deepseek-ai/DeepSeek-OCR"
    MODEL_CACHE_DIR: str = "./models"
    CUDA_VISIBLE_DEVICES: str = "0"
    USE_MOCK_OCR: bool = True  # Set to False to use real OCR model

    # OCR Settings
    DEFAULT_BASE_SIZE: int = 1024
    DEFAULT_IMAGE_SIZE: int = 640
    DEFAULT_CROP_MODE: bool = True
    DEFAULT_TEST_COMPRESS: bool = True

    # File Upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".pdf", ".tiff", ".tif"]
    UPLOAD_TEMP_DIR: str = "/tmp/ocr_uploads"

    # Task
    TASK_TIMEOUT: int = 300
    MAX_CONCURRENT_TASKS: int = 10

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.MODEL_CACHE_DIR, exist_ok=True)
os.makedirs(settings.UPLOAD_TEMP_DIR, exist_ok=True)
os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)
