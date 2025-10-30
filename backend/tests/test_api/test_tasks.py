"""Task management API tests"""

import io
import time
from PIL import Image

def create_test_image():
    """Create a test image"""
    img = Image.new('RGB', (100, 100), color='green')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes

def test_list_tasks(client):
    """Test listing tasks"""

    response = client.get("/api/v1/tasks")

    assert response.status_code == 200

    data = response.json()
    assert "tasks" in data
    assert "total" in data
    assert "limit" in data
    assert "offset" in data

def test_task_statistics(client):
    """Test task statistics"""

    response = client.get("/api/v1/tasks/statistics")

    assert response.status_code == 200

    data = response.json()
    assert "total" in data
    assert "pending" in data
    assert "processing" in data
    assert "completed" in data
    assert "failed" in data

def test_delete_task(client):
    """Test task deletion"""

    # Create a task first
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    upload_response = client.post("/api/v1/upload", files=files)
    file_id = upload_response.json()["file_id"]

    recognize_data = {"file_id": file_id}
    recognize_response = client.post("/api/v1/recognize", json=recognize_data)
    task_id = recognize_response.json()["task_id"]

    # Delete the task
    delete_response = client.delete(f"/api/v1/tasks/{task_id}")

    assert delete_response.status_code == 200
    assert delete_response.json()["success"] is True

def test_batch_delete_tasks(client):
    """Test batch delete tasks"""

    # Create multiple tasks
    task_ids = []

    for i in range(3):
        test_image = create_test_image()
        files = {"file": (f"test{i}.png", test_image, "image/png")}
        upload_response = client.post("/api/v1/upload", files=files)
        file_id = upload_response.json()["file_id"]

        recognize_data = {"file_id": file_id}
        recognize_response = client.post("/api/v1/recognize", json=recognize_data)
        task_ids.append(recognize_response.json()["task_id"])

    # Batch delete
    response = client.post("/api/v1/tasks/batch-delete", json=task_ids)

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["deleted_count"] == 3

def test_clear_completed_tasks(client):
    """Test clearing completed tasks"""

    # Create and complete a task
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    upload_response = client.post("/api/v1/upload", files=files)
    file_id = upload_response.json()["file_id"]

    recognize_data = {"file_id": file_id}
    client.post("/api/v1/recognize", json=recognize_data)

    # Wait for completion
    time.sleep(3)

    # Clear completed tasks
    response = client.post("/api/v1/tasks/clear-completed")

    assert response.status_code == 200
    assert response.json()["success"] is True

def test_list_tasks_with_filter(client):
    """Test listing tasks with status filter"""

    response = client.get("/api/v1/tasks?status=completed&limit=10&offset=0")

    assert response.status_code == 200

    data = response.json()
    assert "tasks" in data
    assert data["limit"] == 10
    assert data["offset"] == 0
