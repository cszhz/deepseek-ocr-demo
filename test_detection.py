#!/usr/bin/env python3
"""Test script to debug object detection coordinates"""

import sys
sys.path.insert(0, '/home/ubuntu/ocr/code/backend')

from app.db.database import SessionLocal
from app.db.models import Task
from sqlalchemy import desc
import json

# Get the most recent detection task
db = SessionLocal()
try:
    task = db.query(Task).filter(Task.type == 'detection').order_by(desc(Task.created_at)).first()

    if task:
        print(f"\n=== Most Recent Detection Task ===")
        print(f"Task ID: {task.id}")
        print(f"Status: {task.status}")
        print(f"File ID: {task.file_id}")

        if task.result:
            print(f"\n=== Result ===")
            result = json.loads(task.result) if isinstance(task.result, str) else task.result
            print(json.dumps(result, indent=2))

        # Get the raw output if available
        if hasattr(task, 'raw_output'):
            print(f"\n=== Raw Model Output ===")
            print(task.raw_output)
    else:
        print("No detection tasks found")

finally:
    db.close()
