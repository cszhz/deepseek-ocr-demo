"""File schemas"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class FileUploadResponse(BaseModel):
    """File upload response"""
    success: bool
    file_id: Optional[str] = None
    filename: Optional[str] = None
    file_size: Optional[int] = None
    file_url: Optional[str] = None
    message: str

class FileInfo(BaseModel):
    """File information"""
    id: str
    filename: str
    original_filename: str
    file_size: int
    file_path: str
    content_type: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
