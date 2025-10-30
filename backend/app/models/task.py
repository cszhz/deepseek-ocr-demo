"""Task model"""

from sqlalchemy import Column, String, Integer, DateTime, JSON, Enum, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.db.database import Base
import uuid

class TaskStatus(str, enum.Enum):
    """Task status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Task(Base):
    """Task model"""

    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    celery_task_id = Column(String, unique=True, index=True)

    # File reference
    file_id = Column(String, ForeignKey("files.id"), nullable=False)

    # Task status
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, index=True)
    progress = Column(Float, default=0.0)

    # Options
    options = Column(JSON, default=dict)

    # Results
    result = Column(JSON)
    error = Column(String)

    # Metrics
    processing_time = Column(Float)
    confidence = Column(Float)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))

    # Relationship
    file = relationship("File", backref="tasks")

    def __repr__(self):
        return f"<Task {self.id} - {self.status}>"
