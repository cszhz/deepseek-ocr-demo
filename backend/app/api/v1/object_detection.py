"""Object Detection API endpoints"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
import re

from app.db.database import get_db
from app.models.task import Task, TaskStatus
from app.models.file import File
from app.core.ocr_engine import get_ocr_engine
from app.services.ocr_service import OCRService

router = APIRouter()
logger = logging.getLogger(__name__)


class DetectRequest(BaseModel):
    """Object detection request"""
    file_id: str
    prompt: Optional[str] = "<image>\nIdentify all objects in the image and output them in bounding boxes."


class DetectResponse(BaseModel):
    """Object detection response"""
    success: bool
    task_id: Optional[str] = None
    message: str


@router.post("/detect", response_model=DetectResponse)
async def detect_objects(
    request: DetectRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start object detection task

    Request body:
    - file_id: ID of uploaded file
    - prompt: Optional custom prompt (default: "Identify all objects in the image and output them in bounding boxes.")

    Returns task_id for status tracking
    """

    try:
        ocr_service = OCRService(db)

        # Verify file exists
        file_exists = await ocr_service.check_file_exists(request.file_id)
        if not file_exists:
            raise HTTPException(status_code=404, detail="File not found")

        # Create task (options=None for object detection, we'll use prompt directly)
        task = await ocr_service.create_task(
            file_id=request.file_id,
            options=None
        )

        # Store prompt in task options after creation
        task.options = {
            "prompt": request.prompt,
            "task_type": "detection"
        }
        db.commit()

        logger.info(f"Object detection task created: {task.id}")

        # Start processing in background
        background_tasks.add_task(
            process_detection_sync,
            task.id,
            request.prompt,
            db
        )

        return DetectResponse(
            success=True,
            task_id=task.id,
            message="Object detection task started"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create detection task: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def process_detection_sync(
    task_id: str,
    prompt: str,
    db: Session
):
    """Process object detection synchronously"""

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

        # Get OCR engine (which can also do object detection)
        ocr_engine = get_ocr_engine()

        # Update progress
        task.progress = 40
        db.commit()

        # Perform object detection
        logger.info(f"Starting object detection: {file_record.file_path}")

        # Use a more specific prompt to avoid excessive output
        detection_prompt = "<image>\nIdentify the main objects in this image. List each unique object once with its bounding box. Format: <|ref|>ObjectName<|/ref|><|det|>[[x1, y1, x2, y2]]<|/det|>"
        logger.info(f"Using prompt: {detection_prompt}")

        result = ocr_engine.recognize(
            image_path=file_record.file_path,
            prompt=detection_prompt,
            base_size=1024,
            image_size=640,
            crop_mode=False  # Don't crop for object detection
        )

        # Parse the result text to extract objects and bounding boxes
        result_text = result["text"]

        # Safety check: if output is suspiciously long, truncate it
        if len(result_text) > 10000:
            logger.warning(f"Model output is very long ({len(result_text)} chars), possibly stuck in a loop. Truncating...")
            # Take only the first 10000 characters
            result_text = result_text[:10000]

        # CRITICAL DEBUG: Log raw output to file for coordinate analysis
        import datetime
        debug_file = f"/app/logs/detection_debug_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(debug_file, 'w') as f:
            f.write(f"=== Detection Debug Log ===\n")
            f.write(f"Task ID: {task_id}\n")
            f.write(f"File ID: {file_record.id}\n")
            f.write(f"Filename: {file_record.filename}\n\n")
            f.write(f"=== RAW MODEL OUTPUT ===\n")
            f.write(result_text)
            f.write(f"\n\n=== END RAW OUTPUT ===\n")

        logger.info(f"=== DeepSeek-OCR Raw Output ===")
        logger.info(f"Result text: {result_text}")
        logger.info(f"Debug log saved to: {debug_file}")
        logger.info(f"==============================")

        objects = parse_objects_from_text(result_text)
        logger.info(f"Parsed objects: {objects}")

        # Get original image dimensions
        orig_width = file_record.width
        orig_height = file_record.height
        logger.info(f"Original image dimensions: {orig_width}x{orig_height}")

        # FIXED: Use 1024x1024 fixed coordinate system
        # DeepSeek-OCR appears to use a fixed 1024x1024 coordinate space
        # regardless of the actual image aspect ratio
        model_width = 1024
        model_height = 1024

        logger.info(f"Model coordinate system: {model_width}x{model_height} (fixed)")

        bounding_boxes = parse_bounding_boxes(result_text, model_width, model_height, orig_width, orig_height)

        # Append coordinate transformation info to debug file
        with open(debug_file, 'a') as f:
            f.write(f"=== Coordinate Transformation ===\n")
            f.write(f"Original Image: {orig_width}x{orig_height}\n")
            f.write(f"Model Coordinate System: {model_width}x{model_height} (fixed)\n")
            f.write(f"Scale Factors: scale_x={orig_width/model_width:.4f}, scale_y={orig_height/model_height:.4f}\n\n")
            f.write(f"Parsed Bounding Boxes:\n")
            for bb in bounding_boxes:
                f.write(f"  {bb['label']}: [{bb['x1']}, {bb['y1']}, {bb['x2']}, {bb['y2']}]\n")

        logger.info(f"Parsed bounding boxes: {bounding_boxes}")
        logger.info(f"Number of bounding boxes: {len(bounding_boxes)}")

        # Complete task with result
        task.status = TaskStatus.COMPLETED
        task.progress = 100
        task.result = {
            "objects": objects,
            "object_count": len(bounding_boxes),  # Use bounding_boxes count for actual detected instances
            "bounding_boxes": bounding_boxes,
            "confidence": result.get("confidence", 0.95),
            "processing_time": result.get("processing_time", 0),
        }
        task.processing_time = result.get("processing_time", 0)
        task.confidence = result.get("confidence", 0.95)
        db.commit()

        logger.info(f"Object detection completed: {task_id}")

    except Exception as e:
        logger.error(f"Task failed: {task_id}, error: {e}", exc_info=True)
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            db.commit()


def parse_bounding_boxes(text: str, model_width: int, model_height: int, orig_width: int, orig_height: int) -> list:
    """Parse bounding boxes from the DeepSeek-OCR result text and convert to original image coordinates

    Expected format from DeepSeek-OCR:
    <|ref|>object_name<|/ref|><|det|>[[x1, y1, x2, y2]]<|/det|>

    Example: <|ref|>Dog<|/ref|><|det|>[[240, 120, 800, 830]]<|/det|>

    The model returns coordinates in its internal coordinate system (model_width x model_height).
    We convert these to the original image coordinate system (orig_width x orig_height).
    """
    bounding_boxes = []

    # Pattern to match DeepSeek-OCR format: <|ref|>label<|/ref|><|det|>[[x1, y1, x2, y2]]<|/det|>
    # Also handle malformed output where commas might be missing (e.g., "20 1013" instead of "20, 1013")
    deepseek_pattern = r'<\|ref\|>([^<]+)<\|/ref\|><\|det\|>\[\[(\d+)[,\s]+(\d+)[,\s]+(\d+)[,\s]+(\d+)\]\]<\|/det\|>'

    matches = re.findall(deepseek_pattern, text)
    logger.info(f"Found {len(matches)} raw bounding box matches")

    # Calculate scale factors to convert from model coordinates to original coordinates
    scale_x = orig_width / model_width
    scale_y = orig_height / model_height

    # Track seen boxes to avoid duplicates
    seen_boxes = set()

    for match in matches:
        label = match[0].strip()
        # Coordinates in model's coordinate system
        try:
            model_x1, model_y1, model_x2, model_y2 = int(match[1]), int(match[2]), int(match[3]), int(match[4])
        except ValueError:
            logger.warning(f"Invalid coordinates for {label}: {match[1:]}")
            continue

        # Validate bounding box
        # 1. Check if coordinates are reasonable (within model coordinate space + some margin)
        if model_x1 < 0 or model_y1 < 0 or model_x2 > model_width * 2 or model_y2 > model_height * 2:
            logger.warning(f"Skipping out-of-range box for {label}: [{model_x1}, {model_y1}, {model_x2}, {model_y2}]")
            continue

        # 2. Check if box has valid dimensions (x2 > x1 and y2 > y1)
        if model_x2 <= model_x1 or model_y2 <= model_y1:
            logger.warning(f"Skipping invalid box dimensions for {label}: [{model_x1}, {model_y1}, {model_x2}, {model_y2}]")
            continue

        # 3. Check if box is too small (likely noise)
        width = model_x2 - model_x1
        height = model_y2 - model_y1
        if width < 10 or height < 10:
            logger.warning(f"Skipping too small box for {label}: width={width}, height={height}")
            continue

        # 4. Check for duplicate boxes
        box_key = (label, model_x1, model_y1, model_x2, model_y2)
        if box_key in seen_boxes:
            continue
        seen_boxes.add(box_key)

        logger.info(f"RAW MODEL COORDS: {label} - [{model_x1}, {model_y1}, {model_x2}, {model_y2}]")

        # Convert to original image coordinate system
        orig_x1 = int(model_x1 * scale_x)
        orig_y1 = int(model_y1 * scale_y)
        orig_x2 = int(model_x2 * scale_x)
        orig_y2 = int(model_y2 * scale_y)

        logger.info(f"SCALED COORDS (before clamp): {label} - [{orig_x1}, {orig_y1}, {orig_x2}, {orig_y2}]")

        # Clamp coordinates to image boundaries (model may return out-of-bounds coordinates)
        orig_x1_clamped = max(0, min(orig_x1, orig_width))
        orig_y1_clamped = max(0, min(orig_y1, orig_height))
        orig_x2_clamped = max(0, min(orig_x2, orig_width))
        orig_y2_clamped = max(0, min(orig_y2, orig_height))

        # Skip if clamping resulted in invalid box
        if orig_x2_clamped <= orig_x1_clamped or orig_y2_clamped <= orig_y1_clamped:
            logger.warning(f"Skipping box that became invalid after clamping: {label}")
            continue

        logger.info(f"FINAL COORDS (after clamp): {label} - [{orig_x1_clamped}, {orig_y1_clamped}, {orig_x2_clamped}, {orig_y2_clamped}]")

        bounding_boxes.append({
            "label": label,
            "x1": orig_x1_clamped,
            "y1": orig_y1_clamped,
            "x2": orig_x2_clamped,
            "y2": orig_y2_clamped,
            "confidence": 0.95  # DeepSeek-OCR doesn't provide per-box confidence, use default
        })

    logger.info(f"After validation, kept {len(bounding_boxes)} valid bounding boxes")

    return bounding_boxes


def parse_objects_from_text(text: str) -> list:
    """Parse detected objects from the DeepSeek-OCR result text

    Expected format: <|ref|>object_name<|/ref|><|det|>[[x1, y1, x2, y2]]<|/det|>
    """
    objects = []

    # Pattern to match DeepSeek-OCR format: <|ref|>label<|/ref|>
    deepseek_ref_pattern = r'<\|ref\|>([^<]+)<\|/ref\|>'

    matches = re.findall(deepseek_ref_pattern, text)

    for match in matches:
        label = match.strip()
        if label and label not in objects:
            objects.append(label)

    # If no objects found, return a placeholder
    if not objects:
        objects = ["Objects detected (see details)"]

    return objects[:20]  # Limit to 20 objects


@router.get("/detect/{task_id}/status")
async def get_detection_status(
    task_id: str,
    db: Session = Depends(get_db)
):
    """Get object detection task status"""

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
