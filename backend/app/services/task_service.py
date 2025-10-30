"""Task management service"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.task import Task, TaskStatus
from app.schemas.task import TaskStatistics
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class TaskService:
    """Task management service"""

    def __init__(self, db: Session):
        self.db = db

    async def list_tasks(
        self,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Task]:
        """List tasks with filtering"""

        query = self.db.query(Task)

        if status:
            query = query.filter(Task.status == status)

        query = query.order_by(Task.created_at.desc())
        query = query.limit(limit).offset(offset)

        return query.all()

    async def count_tasks(self, status: Optional[str] = None) -> int:
        """Count tasks"""

        query = self.db.query(func.count(Task.id))

        if status:
            query = query.filter(Task.status == status)

        return query.scalar()

    async def get_statistics(self) -> TaskStatistics:
        """Get task statistics"""

        total = self.db.query(func.count(Task.id)).scalar()

        stats = {
            "total": total,
            "pending": 0,
            "processing": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0
        }

        # Count by status
        results = self.db.query(
            Task.status,
            func.count(Task.id)
        ).group_by(Task.status).all()

        for status, count in results:
            stats[status.value] = count

        return TaskStatistics(**stats)

    async def delete_task(self, task_id: str):
        """Delete task"""

        task = self.db.query(Task).filter(Task.id == task_id).first()

        if task:
            self.db.delete(task)
            self.db.commit()
            logger.info(f"Task deleted: {task_id}")

    async def batch_delete(self, task_ids: List[str]) -> int:
        """Batch delete tasks"""

        deleted = self.db.query(Task).filter(Task.id.in_(task_ids)).delete(synchronize_session=False)
        self.db.commit()

        logger.info(f"Deleted {deleted} tasks")

        return deleted

    async def clear_completed(self) -> int:
        """Clear completed tasks"""

        deleted = self.db.query(Task).filter(
            Task.status == TaskStatus.COMPLETED
        ).delete(synchronize_session=False)

        self.db.commit()

        logger.info(f"Cleared {deleted} completed tasks")

        return deleted
