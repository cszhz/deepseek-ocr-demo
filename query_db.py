#!/usr/bin/env python3
"""Query detection results from database"""

import sqlite3
import json

# Connect to the database
db_path = '/home/ubuntu/ocr/code/backend/ocr.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get the most recent detection task
cursor.execute("""
    SELECT id, type, status, file_id, result
    FROM tasks
    WHERE type = 'detection'
    ORDER BY created_at DESC
    LIMIT 1
""")

row = cursor.fetchone()

if row:
    task_id, task_type, status, file_id, result = row
    print(f"\n=== Most Recent Detection Task ===")
    print(f"Task ID: {task_id}")
    print(f"Type: {task_type}")
    print(f"Status: {status}")
    print(f"File ID: {file_id}")

    if result:
        print(f"\n=== Result ===")
        result_data = json.loads(result)
        print(json.dumps(result_data, indent=2))

        # Also get file dimensions
        cursor.execute("SELECT width, height, filename FROM files WHERE id = ?", (file_id,))
        file_row = cursor.fetchone()
        if file_row:
            width, height, filename = file_row
            print(f"\n=== Image Info ===")
            print(f"Filename: {filename}")
            print(f"Dimensions: {width}x{height}")
            print(f"Aspect Ratio: {width/height:.3f}")
else:
    print("No detection tasks found")

conn.close()
