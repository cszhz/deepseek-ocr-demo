"""OCR recognition endpoints"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy.orm import Session
from datetime import datetime
import json

from app.db.database import get_db
from app.services.ocr_service import OCRService
from app.schemas.task import (
    RecognizeRequest,
    RecognizeResponse,
    TaskStatusResponse
)
from app.core.ocr_engine import get_ocr_engine
from app.models.task import Task, TaskStatus
from app.models.file import File
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

def process_ocr_sync(task_id: str, db: Session):
    """Process OCR task synchronously (for MVP without Celery)"""

    try:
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

        # Get OCR engine
        ocr_engine = get_ocr_engine()

        # Extract options
        options = task.options or {}
        base_size = options.get('base_size')
        image_size = options.get('image_size')
        crop_mode = options.get('crop_mode')
        language = options.get('language', 'auto')

        # Select prompt based on language
        if language == 'zh':
            prompt = "<image>\n请识别这张图片中的文字。"
        else:
            prompt = "<image>\nFree OCR. "

        # Update progress
        task.progress = 40
        db.commit()

        # Execute OCR
        result = ocr_engine.recognize(
            image_path=file_record.file_path,
            prompt=prompt,
            base_size=base_size,
            image_size=image_size,
            crop_mode=crop_mode
        )

        # Update task with result
        task.status = TaskStatus.COMPLETED
        task.progress = 100
        task.result = result
        task.processing_time = result.get('processing_time')
        task.confidence = result.get('confidence')
        task.completed_at = datetime.now()
        db.commit()

        logger.info(f"Task completed: {task_id}")

    except Exception as e:
        logger.error(f"Task failed: {task_id}, error: {e}", exc_info=True)

        task.status = TaskStatus.FAILED
        task.error = str(e)
        db.commit()

@router.post("/recognize", response_model=RecognizeResponse)
async def recognize_image(
    request: RecognizeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Submit OCR recognition task"""

    ocr_service = OCRService(db)

    # Validate file exists
    file_exists = await ocr_service.check_file_exists(request.file_id)
    if not file_exists:
        raise HTTPException(status_code=404, detail="File not found")

    # Create task
    task = await ocr_service.create_task(
        file_id=request.file_id,
        options=request.options
    )

    # Process in background
    background_tasks.add_task(process_ocr_sync, task.id, db)

    return RecognizeResponse(
        success=True,
        task_id=task.id,
        status="pending",
        message="Task submitted for processing"
    )

@router.get("/recognize/{task_id}/status", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: str,
    db: Session = Depends(get_db)
):
    """Get task status"""

    ocr_service = OCRService(db)
    task = await ocr_service.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskStatusResponse(
        task_id=task.id,
        status=task.status.value,
        progress=task.progress,
        result=task.result,
        error=task.error,
        created_at=task.created_at,
        updated_at=task.updated_at,
        completed_at=task.completed_at
    )

@router.get("/recognize/{task_id}/result")
async def get_task_result(
    task_id: str,
    format: str = "json",
    db: Session = Depends(get_db)
):
    """Get recognition result"""

    ocr_service = OCRService(db)
    task = await ocr_service.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Task not completed yet, current status: {task.status.value}"
        )

    # Return result based on format
    if format == "markdown":
        return {"result": task.result.get("markdown", "")}
    elif format == "text":
        return {"result": task.result.get("text", "")}
    else:
        return {"result": task.result}

@router.get("/recognize/{task_id}/export")
async def export_task_result(
    task_id: str,
    format: str = "txt",
    db: Session = Depends(get_db)
):
    """Export recognition result as downloadable file

    Supported formats:
    - txt: Plain text file
    - md: Markdown file
    - json: JSON file with full result data
    """

    ocr_service = OCRService(db)
    task = await ocr_service.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Task not completed yet, current status: {task.status.value}"
        )

    # Get original filename if available
    file_record = db.query(File).filter(File.id == task.file_id).first()
    base_filename = file_record.original_filename.rsplit('.', 1)[0] if file_record else task_id

    # Prepare content and headers based on format
    if format == "txt":
        content = task.result.get("text", "")
        media_type = "text/plain"
        filename = f"{base_filename}_ocr.txt"
    elif format == "md":
        content = task.result.get("markdown", "")
        media_type = "text/markdown"
        filename = f"{base_filename}_ocr.md"
    elif format == "json":
        content = json.dumps(task.result, indent=2, ensure_ascii=False)
        media_type = "application/json"
        filename = f"{base_filename}_ocr.json"
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format: {format}. Supported formats: txt, md, json"
        )

    # Return file response
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
