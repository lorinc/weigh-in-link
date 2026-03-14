"""
Integration tests for support allocation API endpoints

Tests the complete support system flow including:
- Support budget allocation
- Adding supports to topics
- Removing supports from topics
- Moving supports between topics
- Per-topic cap enforcement (max 2)
- Budget enforcement
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from main import app

client = TestClient(app)


@pytest.fixture
def mock_firestore():
    """Mock Firestore client"""
    with patch('google.cloud.firestore.Client') as mock_client:
        mock_db = MagicMock()
        mock_client.return_value = mock_db
        yield mock_db


@pytest.fixture
def valid_session_token():
    """Mock valid session token"""
    with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
        mock_validate.return_value = {
            "participant_id": "participant123",
            "sprint_id": "sprint123"
        }
        yield "Bearer valid_token"


@pytest.fixture
def mock_sprint_with_budget():
    """Mock sprint with support budget of 5"""
    return {
        "title": "Test Sprint",
        "support_budget": 5,
        "starts_at": datetime.utcnow(),
        "ends_at": datetime(2026, 12, 31),
        "is_archived": False
    }


class TestSupportAllocation:
    """Test support allocation and budget tracking"""
    
    def test_get_support_budget_on_identification(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test participant receives full support budget on identification"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock participant has no supports allocated yet
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = []
        
        response = client.get(
            "/api/v1/sprints/sprint123/supports/budget",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_budget"] == 5
        assert data["allocated"] == 0
        assert data["remaining"] == 5
    
    def test_get_support_budget_with_allocations(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test budget calculation with existing allocations"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock participant has 3 supports allocated
        mock_allocations = [
            MagicMock(to_dict=lambda: {"support_count": 2}),
            MagicMock(to_dict=lambda: {"support_count": 1})
        ]
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = mock_allocations
        
        response = client.get(
            "/api/v1/sprints/sprint123/supports/budget",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_budget"] == 5
        assert data["allocated"] == 3
        assert data["remaining"] == 2


class TestAddSupport:
    """Test adding supports to topics"""
    
    def test_add_single_support_success(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test successfully adding 1 support to a topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 5,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing allocation
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = False
        
        # Mock transaction
        mock_transaction = MagicMock()
        mock_firestore.transaction.return_value.__enter__ = Mock(return_value=mock_transaction)
        mock_firestore.transaction.return_value.__exit__ = Mock(return_value=False)
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 1},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["support_count"] == 1
        assert data["topic_support_count"] == 6
    
    def test_add_two_supports_success(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test successfully adding 2 supports to a topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 5,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing allocation
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = False
        
        # Mock transaction
        mock_transaction = MagicMock()
        mock_firestore.transaction.return_value.__enter__ = Mock(return_value=mock_transaction)
        mock_firestore.transaction.return_value.__exit__ = Mock(return_value=False)
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 2},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["support_count"] == 2
        assert data["topic_support_count"] == 7
    
    def test_add_support_exceeds_per_topic_cap(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test cannot add more than 2 supports per topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 5,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing allocation of 2
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = True
        mock_allocation_doc.to_dict.return_value = {"support_count": 2}
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 1},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "Cannot add more than 2 supports per topic" in response.json()["detail"]
    
    def test_add_support_exceeds_budget(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test cannot exceed total support budget"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 5,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock participant already has 5 supports allocated
        mock_allocations = [
            MagicMock(to_dict=lambda: {"support_count": 2}),
            MagicMock(to_dict=lambda: {"support_count": 2}),
            MagicMock(to_dict=lambda: {"support_count": 1})
        ]
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = mock_allocations
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 1},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "Insufficient support budget" in response.json()["detail"]
    
    def test_add_support_to_archived_topic(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test cannot add support to archived topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock archived topic
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 5,
            "is_archived": True,
            "is_removed": False
        }
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 1},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "Cannot add support to archived topic" in response.json()["detail"]
    
    def test_add_invalid_support_count(self, valid_session_token):
        """Test cannot add 0 or more than 2 supports at once"""
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 0},
            headers={"Authorization": valid_session_token}
        )
        assert response.status_code == 422
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/supports",
            json={"support_count": 3},
            headers={"Authorization": valid_session_token}
        )
        assert response.status_code == 422


class TestRemoveSupport:
    """Test removing supports from topics"""
    
    def test_remove_support_success(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test successfully removing support from a topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 7,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing allocation of 2
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = True
        mock_allocation_doc.to_dict.return_value = {"support_count": 2}
        
        # Mock transaction
        mock_transaction = MagicMock()
        mock_firestore.transaction.return_value.__enter__ = Mock(return_value=mock_transaction)
        mock_firestore.transaction.return_value.__exit__ = Mock(return_value=False)
        
        response = client.delete(
            "/api/v1/sprints/sprint123/topics/topic123/supports?support_count=1",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["support_count"] == 1
        assert data["topic_support_count"] == 6
    
    def test_remove_all_supports(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test removing all supports from a topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 7,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing allocation of 2
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = True
        mock_allocation_doc.to_dict.return_value = {"support_count": 2}
        
        # Mock transaction
        mock_transaction = MagicMock()
        mock_firestore.transaction.return_value.__enter__ = Mock(return_value=mock_transaction)
        mock_firestore.transaction.return_value.__exit__ = Mock(return_value=False)
        
        response = client.delete(
            "/api/v1/sprints/sprint123/topics/topic123/supports?support_count=2",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["support_count"] == 0
        assert data["topic_support_count"] == 5
    
    def test_remove_more_supports_than_allocated(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test cannot remove more supports than allocated"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 7,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing allocation of 1
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = True
        mock_allocation_doc.to_dict.return_value = {"support_count": 1}
        
        response = client.delete(
            "/api/v1/sprints/sprint123/topics/topic123/supports?support_count=2",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "Cannot remove more supports than allocated" in response.json()["detail"]
    
    def test_remove_support_no_allocation(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test cannot remove support when no allocation exists"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "support_count": 5,
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing allocation
        mock_allocation_doc = MagicMock()
        mock_allocation_doc.exists = False
        
        response = client.delete(
            "/api/v1/sprints/sprint123/topics/topic123/supports?support_count=1",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "No supports allocated to this topic" in response.json()["detail"]


class TestMoveSupport:
    """Test moving supports between topics"""
    
    def test_move_support_between_topics(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test moving support from one topic to another"""
        # This is tested through remove + add operations
        # First remove from topic A
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic A exists with allocation
        mock_topic_a_doc = MagicMock()
        mock_topic_a_doc.exists = True
        mock_topic_a_doc.to_dict.return_value = {
            "support_count": 7,
            "is_archived": False,
            "is_removed": False
        }
        
        mock_allocation_a_doc = MagicMock()
        mock_allocation_a_doc.exists = True
        mock_allocation_a_doc.to_dict.return_value = {"support_count": 2}
        
        # Mock transaction
        mock_transaction = MagicMock()
        mock_firestore.transaction.return_value.__enter__ = Mock(return_value=mock_transaction)
        mock_firestore.transaction.return_value.__exit__ = Mock(return_value=False)
        
        # Remove from topic A
        response = client.delete(
            "/api/v1/sprints/sprint123/topics/topicA/supports?support_count=1",
            headers={"Authorization": valid_session_token}
        )
        assert response.status_code == 200
        
        # Then add to topic B
        mock_topic_b_doc = MagicMock()
        mock_topic_b_doc.exists = True
        mock_topic_b_doc.to_dict.return_value = {
            "support_count": 3,
            "is_archived": False,
            "is_removed": False
        }
        
        mock_allocation_b_doc = MagicMock()
        mock_allocation_b_doc.exists = False
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topicB/supports",
            json={"support_count": 1},
            headers={"Authorization": valid_session_token}
        )
        assert response.status_code == 200


class TestListParticipantSupports:
    """Test listing participant's support allocations"""
    
    def test_list_participant_supports(self, mock_firestore, valid_session_token, mock_sprint_with_budget):
        """Test getting list of all topics participant has supported"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint_with_budget
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock support allocations
        mock_allocation_1 = MagicMock()
        mock_allocation_1.id = "topic123"
        mock_allocation_1.to_dict.return_value = {
            "support_count": 2,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        mock_allocation_2 = MagicMock()
        mock_allocation_2.id = "topic456"
        mock_allocation_2.to_dict.return_value = {
            "support_count": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = [
            mock_allocation_1,
            mock_allocation_2
        ]
        
        response = client.get(
            "/api/v1/sprints/sprint123/supports/my-allocations",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["allocations"]) == 2
        assert data["total_allocated"] == 3
        assert data["allocations"][0]["topic_id"] == "topic123"
        assert data["allocations"][0]["support_count"] == 2
        assert data["allocations"][1]["topic_id"] == "topic456"
        assert data["allocations"][1]["support_count"] == 1
