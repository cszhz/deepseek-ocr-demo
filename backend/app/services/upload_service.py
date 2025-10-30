"""Upload service"""

from sqlalchemy.orm import Session
from app.models.file import File
from app.schemas.file import FileInfo
from typing import Optional
from PIL import Image
import logging

logger = logging.getLogger(__name__)

class UploadService:
    """File upload service"""

    def __init__(self, db: Session):
        self.db = db

    async def create_file_record(
        self,
        file_id: str,
        filename: str,
        file_size: int,
        file_path: str,
        content_type: Optional[str] = None
    ) -> File:
        """Create file record in database"""

        # Try to get image dimensions
        width, height = None, None
        try:
            with Image.open(file_path) as img:
                width, height = img.size
        except Exception as e:
            logger.warning(f"Could not get image dimensions: {e}")

        file_record = File(
            id=file_id,
            filename=filename,
            original_filename=filename,
            file_size=file_size,
            file_path=file_path,
            content_type=content_type,
            width=width,
            height=height
        )

        self.db.add(file_record)
        self.db.commit()
        self.db.refresh(file_record)

        return file_record

    async def get_file_info(self, file_id: str) -> Optional[FileInfo]:
        """Get file information"""

        file_record = self.db.query(File).filter(
            File.id == file_id,
            File.is_deleted == False
        ).first()

        if file_record:
            return FileInfo.model_validate(file_record)

        return None

    async def delete_file(self, file_id: str):
        """Delete file record"""

        file_record = self.db.query(File).filter(File.id == file_id).first()

        if file_record:
            file_record.is_deleted = True
            self.db.commit()
