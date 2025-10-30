"""File upload endpoints"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
import uuid
import os

from app.db.database import get_db
from app.services.upload_service import UploadService
from app.services.storage_service import get_storage_service
from app.schemas.file import FileUploadResponse, FileInfo
from app.config import settings

router = APIRouter()

@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload single file"""

    # Validate file type
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}"
        )

    # Validate file size
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds limit: {file_size} > {settings.MAX_UPLOAD_SIZE}"
        )

    # Save file
    upload_service = UploadService(db)
    storage_service = get_storage_service()

    try:
        file_id = str(uuid.uuid4())

        # Upload to storage
        file_path = await storage_service.upload_file(
            file_id=file_id,
            file_content=await file.read(),
            filename=file.filename
        )

        # Save to database
        file_record = await upload_service.create_file_record(
            file_id=file_id,
            filename=file.filename,
            file_size=file_size,
            file_path=file_path,
            content_type=file.content_type
        )

        return FileUploadResponse(
            success=True,
            file_id=file_id,
            filename=file.filename,
            file_size=file_size,
            file_url=file_path,
            message="File uploaded successfully"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/files/{file_id}", response_model=FileInfo)
async def get_file_info(
    file_id: str,
    db: Session = Depends(get_db)
):
    """Get file information"""
    upload_service = UploadService(db)
    file_info = await upload_service.get_file_info(file_id)

    if not file_info:
        raise HTTPException(status_code=404, detail="File not found")

    return file_info

@router.delete("/files/{file_id}")
async def delete_file(
    file_id: str,
    db: Session = Depends(get_db)
):
    """Delete file"""
    upload_service = UploadService(db)
    storage_service = get_storage_service()

    # Get file info
    file_info = await upload_service.get_file_info(file_id)

    if not file_info:
        raise HTTPException(status_code=404, detail="File not found")

    # Delete from storage
    await storage_service.delete_file(file_info.file_path)

    # Delete from database
    await upload_service.delete_file(file_id)

    return {"success": True, "message": "File deleted"}
