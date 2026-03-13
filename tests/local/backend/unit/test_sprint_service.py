"""
Unit tests for Sprint Service (Sprint 2).
Tests sprint creation, retrieval, and update with mocked Firestore.
"""
import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, MagicMock, patch
from google.cloud import firestore

from services.sprint_service import SprintService
from models.sprint import SprintCreate, SprintUpdate


class TestSprintService:
    """Test sprint service with mocked Firestore."""
    
    @pytest.fixture
    def mock_db(self):
        """Create a mock Firestore client."""
        return Mock(spec=firestore.Client)
    
    @pytest.fixture
    def sprint_service(self, mock_db):
        """Create sprint service with mock DB."""
        return SprintService(mock_db)
    
    @pytest.fixture
    def sample_sprint_data(self):
        """Sample sprint creation data."""
        now = datetime.now(timezone.utc)
        return SprintCreate(
            title="Test Sprint",
            welcome_message="Welcome to the test sprint!",
            starts_at=now + timedelta(days=1),
            ends_at=now + timedelta(days=8)
        )
    
    def test_create_sprint_generates_token(self, sprint_service, sample_sprint_data, mock_db):
        """Test that creating a sprint generates admin token."""
        mock_doc_ref = Mock()
        mock_doc_ref.id = "test-sprint-123"
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db.collection.return_value = mock_collection
        
        result = sprint_service.create_sprint(sample_sprint_data, "http://localhost:8000")
        
        assert result.sprint_id == "test-sprint-123"
        assert len(result.admin_token) == 64  # Token should be 64 chars
        assert f"http://localhost:8000/sprint/test-sprint-123/admin/{result.admin_token}" == result.admin_url
    
    def test_create_sprint_sets_state_scheduled(self, sprint_service, sample_sprint_data, mock_db):
        """Test that new sprint with future start date has state 'scheduled'."""
        mock_doc_ref = Mock()
        mock_doc_ref.id = "test-sprint-123"
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db.collection.return_value = mock_collection
        
        with patch('services.sprint_service.AuthService'):
            sprint_service.create_sprint(sample_sprint_data, "http://localhost:8000")
            
            # Check that set was called with state='scheduled'
            call_args = mock_doc_ref.set.call_args[0][0]
            assert call_args['state'] == 'scheduled'
    
    def test_get_sprint_returns_none_if_not_found(self, sprint_service, mock_db):
        """Test that get_sprint returns None for non-existent sprint."""
        mock_doc_ref = Mock()
        mock_doc = Mock()
        mock_doc.exists = False
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db.collection.return_value = mock_collection
        
        result = sprint_service.get_sprint("non-existent-id")
        
        assert result is None
    
    def test_get_sprint_returns_data_without_token_hash(self, sprint_service, mock_db):
        """Test that get_sprint excludes admin_token_hash from response."""
        now = datetime.now(timezone.utc)
        mock_doc_ref = Mock()
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {
            "title": "Test Sprint",
            "welcome_message": "Welcome!",
            "starts_at": now + timedelta(days=1),
            "ends_at": now + timedelta(days=8),
            "state": "scheduled",
            "support_budget": 5,
            "email_verification_required": False,
            "is_archived": False,
            "admin_token_hash": "secret-hash-should-not-be-returned",
            "created_at": now,
            "updated_at": now
        }
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db.collection.return_value = mock_collection
        
        result = sprint_service.get_sprint("test-sprint-123")
        
        assert result is not None
        assert result.title == "Test Sprint"
        # admin_token_hash should not be in the response model
        assert not hasattr(result, 'admin_token_hash')
    
    def test_update_sprint_validates_admin_token(self, sprint_service, mock_db):
        """Test that update_sprint validates admin token."""
        now = datetime.now(timezone.utc)
        mock_doc_ref = Mock()
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {
            "title": "Test Sprint",
            "starts_at": now + timedelta(days=1),
            "ends_at": now + timedelta(days=8),
            "state": "scheduled",
            "admin_token_hash": "hash123"
        }
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db.collection.return_value = mock_collection
        
        update_data = SprintUpdate(
            admin_token="wrong-token",
            title="Updated Title"
        )
        
        # Should raise PermissionError for invalid token
        with pytest.raises(PermissionError, match="Invalid admin token"):
            sprint_service.update_sprint("test-sprint-123", update_data)
    
    def test_update_sprint_updates_fields(self, sprint_service, mock_db):
        """Test that update_sprint updates provided fields."""
        now = datetime.now(timezone.utc)
        future_start = now + timedelta(days=1)
        future_end = now + timedelta(days=8)
        
        # Generate a real token/hash pair for testing
        from services.auth import AuthService
        auth = AuthService()
        valid_token, token_hash = auth.generate_admin_token()
        
        mock_doc_ref = Mock()
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {
            "title": "Test Sprint",
            "welcome_message": "Welcome!",
            "starts_at": future_start,
            "ends_at": future_end,
            "state": "scheduled",
            "support_budget": 5,
            "email_verification_required": False,
            "is_archived": False,
            "admin_token_hash": token_hash,
            "created_at": now,
            "updated_at": now
        }
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db.collection.return_value = mock_collection
        
        update_data = SprintUpdate(
            admin_token=valid_token,
            title="Updated Title"
        )
        
        # Mock get_sprint to return updated data
        with patch.object(sprint_service, 'get_sprint') as mock_get:
            mock_get.return_value = Mock(title="Updated Title")
            
            result = sprint_service.update_sprint("test-sprint-123", update_data)
            
            # Should succeed
            assert result is not None
            mock_doc_ref.update.assert_called_once()
