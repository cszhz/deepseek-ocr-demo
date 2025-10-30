"""Image Understanding API endpoints"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
import asyncio

from app.db.database import get_db
from app.models.task import Task, TaskStatus
from app.models.file import File
from app.core.ocr_engine import get_ocr_engine
from app.services.ocr_service import OCRService

router = APIRouter()
logger = logging.getLogger(__name__)


class UnderstandRequest(BaseModel):
    """Image understanding request"""
    file_id: str
    prompt: Optional[str] = "<image>\nImage description:"


class UnderstandResponse(BaseModel):
    """Image understanding response"""
    success: bool
    task_id: Optional[str] = None
    message: str


@router.post("/understand", response_model=UnderstandResponse)
async def understand_image(
    request: UnderstandRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start image understanding task

    Request body:
    - file_id: ID of uploaded file
    - prompt: Optional custom prompt (default: "Describe this image in detail.")

    Returns task_id for status tracking
    """

    try:
        ocr_service = OCRService(db)

        # Verify file exists
        file_exists = await ocr_service.check_file_exists(request.file_id)
        if not file_exists:
            raise HTTPException(status_code=404, detail="File not found")

        # Create task with empty options dict
        task = await ocr_service.create_task(
            file_id=request.file_id,
            options={}
        )

        # Store prompt in task options after creation
        task.options = {
            "prompt": request.prompt,
            "task_type": "understanding"
        }
        db.commit()

        logger.info(f"Image understanding task created: {task.id}")

        # Start processing in background
        background_tasks.add_task(
            process_understanding_sync,
            task.id,
            request.prompt,
            db
        )

        return UnderstandResponse(
            success=True,
            task_id=task.id,
            message="Image understanding task started"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create understanding task: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def process_understanding_sync(
    task_id: str,
    prompt: str,
    db: Session
):
    """Process image understanding synchronously"""

    try:
        # Get task
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            logger.error(f"Task not found: {task_id}")
            return

        # Get file
        file_record = db.query(File).filter(File.id == task.file_id).first()
        if not file_record:
            task.status = TaskStatus.FAILED
            task.error = "File not found"
            db.commit()
            return

        # Update status
        task.status = TaskStatus.PROCESSING
        task.progress = 20
        db.commit()

        # Get OCR engine (which can also do image understanding)
        ocr_engine = get_ocr_engine()

        # Update progress
        task.progress = 40
        db.commit()

        # Perform image understanding
        logger.info(f"Starting image understanding: {file_record.file_path}")
        logger.info(f"Using prompt: {prompt}")

        # Update progress - starting image understanding
        task.progress = 60
        db.commit()

        # Log the raw result from model
        result = ocr_engine.recognize(
            image_path=file_record.file_path,
            prompt=prompt,
            base_size=1024,
            image_size=640,
            crop_mode=False  # Don't crop for image understanding
        )

        # Update progress - image understanding completed, processing results
        task.progress = 80
        db.commit()

        logger.info(f"=== Image Understanding Raw Result ===")
        logger.info(f"Result text length: {len(result.get('text', ''))}")
        logger.info(f"Result text: {result.get('text', '')[:500]}...")
        logger.info(f"=====================================")

        # If result is empty, the model might not support this type of prompt
        # Try to extract any useful information
        result_text = result.get("text", "").strip()
        if not result_text:
            result_text = "Unable to generate image description. The model may require a different prompt format."
            logger.warning("Image understanding returned empty result")

        # Complete task with result
        task.status = TaskStatus.COMPLETED
        task.progress = 100
        task.result = {
            "description": result_text,
            "confidence": result.get("confidence", 0.95),
            "processing_time": result.get("processing_time", 0),
        }
        task.processing_time = result.get("processing_time", 0)
        task.confidence = result.get("confidence", 0.95)
        db.commit()

        logger.info(f"Image understanding completed: {task_id}")

    except Exception as e:
        logger.error(f"Task failed: {task_id}, error: {e}", exc_info=True)
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            db.commit()


@router.get("/understand/{task_id}/status")
async def get_understanding_status(
    task_id: str,
    db: Session = Depends(get_db)
):
    """Get image understanding task status"""

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "task_id": task.id,
        "status": task.status.value,
        "progress": task.progress,
        "result": task.result,
        "error": task.error,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None
    }
