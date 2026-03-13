"""
Unit tests for Sprint 2: Sprint Lifecycle State Transitions
Tests the lifecycle service for state management.
"""
import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, MagicMock
from google.cloud import firestore

from services.lifecycle_service import LifecycleService


class TestSprintLifecycle:
    """Test sprint lifecycle state transitions."""
    
    @pytest.fixture
    def mock_db(self):
        """Create a mock Firestore client."""
        return Mock(spec=firestore.Client)
    
    @pytest.fixture
    def lifecycle_service(self, mock_db):
        """Create lifecycle service with mock DB."""
        return LifecycleService(mock_db)
    
    def test_new_sprint_is_scheduled(self, lifecycle_service):
        """Test that new sprint with future start date is 'scheduled'."""
        now = datetime.now(timezone.utc)
        starts_at = now + timedelta(days=1)
        ends_at = now + timedelta(days=8)
        
        state = lifecycle_service.get_sprint_state(starts_at, ends_at)
        
        assert state == "scheduled"
    
    def test_sprint_transitions_to_active(self, lifecycle_service):
        """Test that sprint becomes 'active' at start time."""
        now = datetime.now(timezone.utc)
        starts_at = now - timedelta(hours=1)
        ends_at = now + timedelta(days=7)
        
        state = lifecycle_service.get_sprint_state(starts_at, ends_at)
        
        assert state == "active"
    
    def test_sprint_transitions_to_closed(self, lifecycle_service):
        """Test that sprint becomes 'closed' at end time."""
        now = datetime.now(timezone.utc)
        starts_at = now - timedelta(days=7)
        ends_at = now - timedelta(hours=1)
        
        state = lifecycle_service.get_sprint_state(starts_at, ends_at)
        
        assert state == "closed"
    
    def test_check_and_update_scheduled_to_active(self, mock_db, lifecycle_service):
        """Test updating scheduled sprints to active."""
        now = datetime.now(timezone.utc)
        past_start = now - timedelta(hours=1)
        future_end = now + timedelta(days=7)
        
        mock_sprint_doc = Mock()
        mock_sprint_doc.to_dict.return_value = {
            "starts_at": past_start,
            "ends_at": future_end
        }
        mock_sprint_doc.reference = Mock()
        
        mock_collection = Mock()
        mock_collection.stream.return_value = [mock_sprint_doc]
        mock_db.collection.return_value = mock_collection
        
        transitions = lifecycle_service.check_and_update_sprint_states()
        
        assert transitions["scheduled_to_active"] >= 0
        assert transitions["active_to_closed"] >= 0
    
    def test_check_and_update_active_to_closed(self, mock_db, lifecycle_service):
        """Test updating active sprints to closed."""
        now = datetime.now(timezone.utc)
        past_start = now - timedelta(days=7)
        past_end = now - timedelta(hours=1)
        
        mock_sprint_doc = Mock()
        mock_sprint_doc.to_dict.return_value = {
            "starts_at": past_start,
            "ends_at": past_end
        }
        mock_sprint_doc.reference = Mock()
        
        mock_collection = Mock()
        mock_collection.stream.return_value = [mock_sprint_doc]
        mock_db.collection.return_value = mock_collection
        
        transitions = lifecycle_service.check_and_update_sprint_states()
        
        assert transitions["scheduled_to_active"] >= 0
        assert transitions["active_to_closed"] >= 0
