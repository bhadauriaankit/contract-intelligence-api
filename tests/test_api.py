import pytest
from io import BytesIO

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_metrics_endpoint(client):
    """Test metrics endpoint"""
    response = client.get("/metrics/")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "total_pages_processed" in data

def test_ingest_invalid_file(client):
    """Test ingesting non-PDF file"""
    file_content = b"This is not a PDF"
    files = {"files": ("test.txt", BytesIO(file_content), "text/plain")}
    
    response = client.post("/ingest/", files=files)
    assert response.status_code == 200
    data = response.json()
    assert len(data["failed"]) > 0

def test_extract_nonexistent_document(client):
    """Test extracting from non-existent document"""
    response = client.post(
        "/extract/",
        json={"document_id": "nonexistent-id"}
    )
    assert response.status_code == 404

def test_ask_without_documents(client):
    """Test asking question without any documents"""
    response = client.post(
        "/ask/",
        json={"question": "What is the term?", "top_k": 5}
    )
    assert response.status_code in [404, 500]

def test_audit_nonexistent_document(client):
    """Test auditing non-existent document"""
    response = client.post(
        "/audit/",
        json={"document_id": "nonexistent-id"}
    )
    assert response.status_code == 404