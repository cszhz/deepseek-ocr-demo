#!/usr/bin/env python3
"""Check database schema"""

import sqlite3

db_path = '/home/ubuntu/ocr/code/backend/ocr.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("=== Tables in database ===")
for table in tables:
    print(f"- {table[0]}")

    # Get table schema
    cursor.execute(f"PRAGMA table_info({table[0]});")
    columns = cursor.fetchall()
    print(f"  Columns: {', '.join([col[1] for col in columns])}")

    # Get row count
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]};")
    count = cursor.fetchone()[0]
    print(f"  Rows: {count}")
    print()

conn.close()
