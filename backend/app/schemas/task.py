"""Task schemas"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any, List

class RecognizeOptions(BaseModel):
    """OCR recognition options"""
    language: str = "auto"
    output_format: str = "markdown"
    base_size: Optional[int] = None
    image_size: Optional[int] = None
    crop_mode: Optional[bool] = None

class RecognizeRequest(BaseModel):
    """Recognize request"""
    file_id: str
    options: Optional[RecognizeOptions] = None

class RecognizeResponse(BaseModel):
    """Recognize response"""
    success: bool
    task_id: Optional[str] = None
    status: str
    message: str

class TaskStatusResponse(BaseModel):
    """Task status response"""
    task_id: str
    status: str
    progress: float
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TaskListItem(BaseModel):
    """Task list item"""
    id: str
    file_id: str
    status: str
    progress: float
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TaskListResponse(BaseModel):
    """Task list response"""
    tasks: List[TaskListItem]
    total: int
    limit: int
    offset: int

class TaskStatistics(BaseModel):
    """Task statistics"""
    total: int
    pending: int
    processing: int
    completed: int
    failed: int
    cancelled: int

class ExportRequest(BaseModel):
    """Export request"""
    task_id: str
    format: str = "markdown"
