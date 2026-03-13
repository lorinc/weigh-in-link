"""
Sprint 1 UAT - Sprint CRUD Operations

Validates sprint creation, retrieval, update, and archival:
- Sprint creation via API
- Sprint document stored in Firestore
- Sprint retrieval by ID
- Sprint update with admin token
- Sprint archival

Related:
- Functional Spec: Section 6 (Sprint Setup)
- Firestore Data Model: sprints collection
"""

import os
from datetime import datetime, timedelta
import pytest
import requests
from google.cloud import firestore


API_BASE_URL = os.getenv("STAGING_URL", "http://localhost:8000")
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "weigh-in-link")


@pytest.fixture(scope="module")
def db():
    """Initialize Firestore client"""
    return firestore.Client(project=GCP_PROJECT_ID)


@pytest.fixture(scope="module")
def created_sprint(db):
    """Create a test sprint and clean up after tests"""
    sprint_data = {
        "title": "Test Sprint for UAT",
        "welcome_message": "Welcome to our test sprint. This is a user acceptance test to validate sprint creation functionality.",
        "starts_at": (datetime.now() + timedelta(days=1)).isoformat(),
        "ends_at": (datetime.now() + timedelta(days=8)).isoformat(),
        "support_budget": 5,
        "email_verification_required": False
    }
    
    response = requests.post(f"{API_BASE_URL}/api/v1/sprints", json=sprint_data)
    assert response.status_code == 201
    
    data = response.json()
    sprint_id = data["sprint_id"]
    admin_token = data["admin_token"]
    
    yield {"sprint_id": sprint_id, "admin_token": admin_token, "data": data}
    
    # Cleanup
    try:
        db.collection("sprints").document(sprint_id).delete()
    except Exception:
        pass


class TestSprintCreation:
    """Test sprint creation functionality"""

    def test_creates_sprint_with_valid_data(self, created_sprint):
        """Sprint is created with valid data"""
        data = created_sprint["data"]
        
        assert "sprint_id" in data
        assert "admin_token" in data
        assert "public_url" in data
        assert "admin_url" in data

    def test_stores_sprint_in_firestore(self, db, created_sprint):
        """Sprint document is stored in Firestore"""
        sprint_id = created_sprint["sprint_id"]
        
        sprint_doc = db.collection("sprints").document(sprint_id).get()
        assert sprint_doc.exists
        
        data = sprint_doc.to_dict()
        assert data["title"] == "Test Sprint for UAT"
        assert data["support_budget"] == 5
        assert data["is_archived"] is False

    def test_validates_required_fields(self):
        """API validates required fields"""
        invalid_data = {
            "title": "Missing required fields"
            # Missing welcome_message, starts_at, ends_at
        }
        
        response = requests.post(f"{API_BASE_URL}/api/v1/sprints", json=invalid_data)
        assert response.status_code == 422
        
        data = response.json()
        assert "detail" in data
        assert isinstance(data["detail"], list)

    def test_validates_date_constraints(self):
        """API validates date constraints (end after start)"""
        invalid_data = {
            "title": "Invalid dates",
            "welcome_message": "Test",
            "starts_at": "2026-01-15T10:00:00Z",
            "ends_at": "2026-01-10T10:00:00Z"  # Before start
        }
        
        response = requests.post(f"{API_BASE_URL}/api/v1/sprints", json=invalid_data)
        assert response.status_code == 422
        
        data = response.json()
        assert "detail" in data
        detail_str = str(data["detail"]).lower()
        assert "end" in detail_str and "after" in detail_str and "start" in detail_str


class TestSprintRetrieval:
    """Test sprint retrieval functionality"""

    def test_retrieves_sprint_by_id(self, created_sprint):
        """Sprint can be retrieved by ID (public access)"""
        sprint_id = created_sprint["sprint_id"]
        
        response = requests.get(f"{API_BASE_URL}/api/v1/sprints/{sprint_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["sprint_id"] == sprint_id
        assert "title" in data
        assert "welcome_message" in data
        
        # Admin token hash should NOT be exposed
        assert "admin_token_hash" not in data

    def test_returns_404_for_nonexistent_sprint(self):
        """Non-existent sprint returns 404"""
        response = requests.get(f"{API_BASE_URL}/api/v1/sprints/nonexistent-sprint-id")
        assert response.status_code == 404


class TestSprintUpdate:
    """Test sprint update functionality"""

    def test_updates_sprint_with_valid_admin_token(self, db, created_sprint):
        """Sprint can be updated with valid admin token"""
        sprint_id = created_sprint["sprint_id"]
        admin_token = created_sprint["admin_token"]
        
        update_data = {
            "title": "Updated Test Sprint Title",
            "admin_token": admin_token
        }
        
        response = requests.patch(
            f"{API_BASE_URL}/api/v1/sprints/{sprint_id}",
            json=update_data
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Test Sprint Title"
        
        # Verify in Firestore
        sprint_doc = db.collection("sprints").document(sprint_id).get()
        assert sprint_doc.to_dict()["title"] == "Updated Test Sprint Title"

    def test_rejects_update_without_admin_token(self, created_sprint):
        """Update without admin token is rejected"""
        sprint_id = created_sprint["sprint_id"]
        
        update_data = {"title": "Updated without token"}
        
        response = requests.patch(
            f"{API_BASE_URL}/api/v1/sprints/{sprint_id}",
            json=update_data
        )
        assert response.status_code == 422

    def test_rejects_update_with_invalid_admin_token(self, created_sprint):
        """Update with invalid admin token is rejected"""
        sprint_id = created_sprint["sprint_id"]
        
        update_data = {
            "title": "Unauthorized Update",
            "admin_token": "invalid-token-12345678901234567890"
        }
        
        response = requests.patch(
            f"{API_BASE_URL}/api/v1/sprints/{sprint_id}",
            json=update_data
        )
        assert response.status_code == 403


class TestSprintArchival:
    """Test sprint archival functionality"""

    def test_archives_sprint_with_admin_token(self, db, created_sprint):
        """Sprint can be archived with admin token"""
        sprint_id = created_sprint["sprint_id"]
        admin_token = created_sprint["admin_token"]
        
        response = requests.post(
            f"{API_BASE_URL}/api/v1/sprints/{sprint_id}/archive",
            json={"admin_token": admin_token}
        )
        assert response.status_code == 200
        assert response.json()["is_archived"] is True
        
        # Verify in Firestore
        sprint_doc = db.collection("sprints").document(sprint_id).get()
        assert sprint_doc.to_dict()["is_archived"] is True
