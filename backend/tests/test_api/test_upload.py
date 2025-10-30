"""Upload API tests"""

import io
from PIL import Image

def create_test_image():
    """Create a test image"""
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes

def test_upload_file(client):
    """Test file upload"""
    test_image = create_test_image()

    files = {"file": ("test.png", test_image, "image/png")}
    response = client.post("/api/v1/upload", files=files)

    assert response.status_code == 200

    data = response.json()
    assert data["success"] is True
    assert "file_id" in data
    assert data["filename"] == "test.png"
    assert data["message"] == "File uploaded successfully"

    return data["file_id"]

def test_upload_invalid_file_type(client):
    """Test upload with invalid file type"""
    files = {"file": ("test.txt", io.BytesIO(b"test"), "text/plain")}
    response = client.post("/api/v1/upload", files=files)

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]

def test_get_file_info(client):
    """Test get file information"""
    # First upload a file
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    upload_response = client.post("/api/v1/upload", files=files)

    file_id = upload_response.json()["file_id"]

    # Get file info
    response = client.get(f"/api/v1/files/{file_id}")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == file_id
    assert data["filename"] == "test.png"
    assert data["file_size"] > 0

def test_get_nonexistent_file(client):
    """Test get non-existent file"""
    response = client.get("/api/v1/files/nonexistent-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"

def test_delete_file(client):
    """Test file deletion"""
    # First upload a file
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    upload_response = client.post("/api/v1/upload", files=files)

    file_id = upload_response.json()["file_id"]

    # Delete the file
    response = client.delete(f"/api/v1/files/{file_id}")

    assert response.status_code == 200
    assert response.json()["success"] is True

    # Verify file is deleted
    get_response = client.get(f"/api/v1/files/{file_id}")
    assert get_response.status_code == 404
