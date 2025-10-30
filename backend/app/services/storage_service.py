"""Storage service - supports local and MinIO"""

import os
import shutil
import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

class LocalStorageService:
    """Local file storage"""

    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)

    async def upload_file(
        self,
        file_id: str,
        file_content: bytes,
        filename: str
    ) -> str:
        """Upload file to local storage"""

        file_dir = os.path.join(self.upload_dir, file_id)
        os.makedirs(file_dir, exist_ok=True)

        file_path = os.path.join(file_dir, filename)

        with open(file_path, 'wb') as f:
            f.write(file_content)

        logger.info(f"File uploaded: {file_path}")

        return file_path

    def download_file(self, file_path: str) -> bytes:
        """Download file from local storage"""

        with open(file_path, 'rb') as f:
            content = f.read()

        return content

    async def delete_file(self, file_path: str):
        """Delete file from local storage"""

        if os.path.exists(file_path):
            file_dir = os.path.dirname(file_path)
            shutil.rmtree(file_dir, ignore_errors=True)
            logger.info(f"File deleted: {file_path}")

    def get_file_url(self, file_path: str) -> str:
        """Get file URL"""
        return file_path

class MinIOStorageService:
    """MinIO object storage (for production)"""

    def __init__(self):
        try:
            from minio import Minio

            self.client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE
            )

            self._ensure_bucket_exists()

        except ImportError:
            logger.warning("MinIO not installed, falling back to local storage")
            raise

    def _ensure_bucket_exists(self):
        """Ensure bucket exists"""
        if not self.client.bucket_exists(settings.MINIO_BUCKET):
            self.client.make_bucket(settings.MINIO_BUCKET)
            logger.info(f"Bucket created: {settings.MINIO_BUCKET}")

    async def upload_file(
        self,
        file_id: str,
        file_content: bytes,
        filename: str
    ) -> str:
        """Upload file to MinIO"""
        import io

        object_name = f"uploads/{file_id}/{filename}"

        self.client.put_object(
            settings.MINIO_BUCKET,
            object_name,
            io.BytesIO(file_content),
            length=len(file_content)
        )

        file_url = f"http://{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET}/{object_name}"

        logger.info(f"File uploaded to MinIO: {file_url}")

        return file_url

    def download_file(self, object_name: str) -> bytes:
        """Download file from MinIO"""

        response = self.client.get_object(settings.MINIO_BUCKET, object_name)
        content = response.read()
        response.close()
        response.release_conn()

        return content

    async def delete_file(self, object_name: str):
        """Delete file from MinIO"""

        self.client.remove_object(settings.MINIO_BUCKET, object_name)
        logger.info(f"File deleted from MinIO: {object_name}")

    def get_file_url(self, object_name: str, expires: int = 3600) -> str:
        """Get presigned URL"""

        url = self.client.presigned_get_object(
            settings.MINIO_BUCKET,
            object_name,
            expires=expires
        )

        return url

# Factory function
def get_storage_service():
    """Get storage service instance"""
    if settings.STORAGE_TYPE == "minio":
        try:
            return MinIOStorageService()
        except:
            logger.warning("MinIO unavailable, using local storage")

    return LocalStorageService()
