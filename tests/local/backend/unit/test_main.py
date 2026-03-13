import os
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

# Mock environment and Firestore before importing main
os.environ["GCP_PROJECT_ID"] = "test-project"

with patch("google.cloud.firestore.Client") as mock_firestore:
    mock_firestore.return_value = Mock()
    from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Create a Weigh-In Sprint" in response.text


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_status():
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "environment" in data
    assert "version" in data
    assert data["status"] == "running"
