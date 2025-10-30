"""Task management endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.db.database import get_db
from app.services.task_service import TaskService
from app.schemas.task import TaskListResponse, TaskStatistics, TaskListItem

router = APIRouter()

@router.get("/tasks", response_model=TaskListResponse)
async def list_tasks(
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List tasks with filtering"""

    task_service = TaskService(db)
    tasks = await task_service.list_tasks(
        status=status,
        limit=limit,
        offset=offset
    )

    total = await task_service.count_tasks(status=status)

    task_items = [TaskListItem(
        id=task.id,
        file_id=task.file_id,
        status=task.status.value,
        progress=task.progress,
        created_at=task.created_at,
        completed_at=task.completed_at
    ) for task in tasks]

    return TaskListResponse(
        tasks=task_items,
        total=total,
        limit=limit,
        offset=offset
    )

@router.get("/tasks/statistics", response_model=TaskStatistics)
async def get_task_statistics(db: Session = Depends(get_db)):
    """Get task statistics"""

    task_service = TaskService(db)
    stats = await task_service.get_statistics()

    return stats

@router.delete("/tasks/{task_id}")
async def delete_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """Delete task"""

    task_service = TaskService(db)
    await task_service.delete_task(task_id)

    return {"success": True, "message": "Task deleted"}

@router.post("/tasks/batch-delete")
async def batch_delete_tasks(
    task_ids: List[str],
    db: Session = Depends(get_db)
):
    """Batch delete tasks"""

    task_service = TaskService(db)
    deleted_count = await task_service.batch_delete(task_ids)

    return {
        "success": True,
        "deleted_count": deleted_count,
        "message": f"Deleted {deleted_count} tasks"
    }

@router.post("/tasks/clear-completed")
async def clear_completed_tasks(db: Session = Depends(get_db)):
    """Clear completed tasks"""

    task_service = TaskService(db)
    deleted_count = await task_service.clear_completed()

    return {
        "success": True,
        "deleted_count": deleted_count,
        "message": f"Cleared {deleted_count} completed tasks"
    }
