"""OCR service"""

from sqlalchemy.orm import Session
from app.models.task import Task, TaskStatus
from app.models.file import File
from app.schemas.task import RecognizeOptions
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class OCRService:
    """OCR recognition service"""

    def __init__(self, db: Session):
        self.db = db

    async def check_file_exists(self, file_id: str) -> bool:
        """Check if file exists"""
        file_record = self.db.query(File).filter(File.id == file_id).first()
        return file_record is not None

    async def create_task(
        self,
        file_id: str,
        options: Optional[RecognizeOptions] = None
    ) -> Task:
        """Create OCR task"""

        task = Task(
            file_id=file_id,
            status=TaskStatus.PENDING,
            progress=0.0,
            options=options.dict() if options else {}
        )

        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)

        logger.info(f"Task created: {task.id}")

        return task

    async def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID"""
        return self.db.query(Task).filter(Task.id == task_id).first()

    async def update_task_celery_id(self, task_id: str, celery_task_id: str):
        """Update task with Celery task ID"""
        task = await self.get_task(task_id)
        if task:
            task.celery_task_id = celery_task_id
            self.db.commit()

    async def cancel_task(self, task_id: str):
        """Cancel task"""
        task = await self.get_task(task_id)

        if not task:
            raise ValueError(f"Task not found: {task_id}")

        if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
            raise ValueError(f"Cannot cancel task in status: {task.status}")

        task.status = TaskStatus.CANCELLED
        self.db.commit()

        logger.info(f"Task cancelled: {task_id}")
