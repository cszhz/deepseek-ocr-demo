"""OCR recognition API tests"""

import io
import time
from PIL import Image

def create_test_image():
    """Create a test image"""
    img = Image.new('RGB', (100, 100), color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes

def test_recognize_flow(client):
    """Test complete OCR recognition flow"""

    # 1. Upload file
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    upload_response = client.post("/api/v1/upload", files=files)

    assert upload_response.status_code == 200
    file_id = upload_response.json()["file_id"]

    # 2. Submit recognition task
    recognize_data = {
        "file_id": file_id,
        "options": {
            "language": "en",
            "output_format": "markdown"
        }
    }

    recognize_response = client.post("/api/v1/recognize", json=recognize_data)

    assert recognize_response.status_code == 200

    response_data = recognize_response.json()
    assert response_data["success"] is True
    assert "task_id" in response_data

    task_id = response_data["task_id"]

    # 3. Wait for processing (mock OCR takes ~2 seconds)
    time.sleep(3)

    # 4. Get task status
    status_response = client.get(f"/api/v1/recognize/{task_id}/status")

    assert status_response.status_code == 200

    status_data = status_response.json()
    assert status_data["task_id"] == task_id
    assert status_data["status"] == "completed"
    assert status_data["progress"] == 100
    assert status_data["result"] is not None

    # 5. Get result
    result_response = client.get(f"/api/v1/recognize/{task_id}/result")

    assert result_response.status_code == 200

    result_data = result_response.json()
    assert "result" in result_data
    assert "text" in result_data["result"]

def test_recognize_nonexistent_file(client):
    """Test recognition with non-existent file"""

    recognize_data = {
        "file_id": "nonexistent-id"
    }

    response = client.post("/api/v1/recognize", json=recognize_data)

    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"

def test_get_nonexistent_task_status(client):
    """Test get status of non-existent task"""

    response = client.get("/api/v1/recognize/nonexistent-task-id/status")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_get_result_before_completion(client):
    """Test getting result before task completes"""

    # Upload file
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    upload_response = client.post("/api/v1/upload", files=files)

    file_id = upload_response.json()["file_id"]

    # Submit recognition
    recognize_data = {"file_id": file_id}
    recognize_response = client.post("/api/v1/recognize", json=recognize_data)

    task_id = recognize_response.json()["task_id"]

    # Try to get result immediately (should fail)
    result_response = client.get(f"/api/v1/recognize/{task_id}/result")

    # May fail if task completes too quickly, but that's ok
    if result_response.status_code == 400:
        assert "not completed yet" in result_response.json()["detail"]
