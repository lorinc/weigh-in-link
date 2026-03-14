"""
Integration tests for topic API endpoints

Tests the complete topic management flow including:
- Topic creation
- Topic listing
- Topic search
- Duplicate detection
- Character count feedback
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
def sample_topic_body():
    """Sample topic body that meets character requirements"""
    return "This is a test topic that has enough characters to meet the minimum requirement of 200 characters. " * 3


class TestTopicCreation:
    """Test topic creation endpoint"""
    
    def test_create_topic_success(self, mock_firestore, valid_session_token, sample_topic_body):
        """Test successful topic creation"""
        # Mock rate limit check
        mock_firestore.collection.return_value.document.return_value.collection.return_value.where.return_value.stream.return_value = []
        
        # Mock topic creation
        mock_doc_ref = MagicMock()
        mock_doc_ref.id = "topic123"
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value = mock_doc_ref
        
        # Mock get topic
        mock_doc = MagicMock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {
            "participant_id": "participant123",
            "body": sample_topic_body,
            "support_count": 0,
            "is_archived": False,
            "is_removed": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_activity_at": datetime.utcnow()
        }
        mock_doc.id = "topic123"
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_doc
        
        # Mock get participant pseudonym
        mock_participant_doc = MagicMock()
        mock_participant_doc.exists = True
        mock_participant_doc.to_dict.return_value = {"pseudonym": "Green Porcupine"}
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics",
            json={"body": sample_topic_body},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "topic_id" in data
        assert data["body"] == sample_topic_body
        assert data["support_count"] == 0
        assert data["is_archived"] == False
    
    def test_create_topic_too_short(self, valid_session_token):
        """Test creating topic with too few characters"""
        response = client.post(
            "/api/v1/sprints/sprint123/topics",
            json={"body": "Too short"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 422
    
    def test_create_topic_too_long(self, valid_session_token):
        """Test creating topic with too many characters"""
        long_body = "x" * 501
        response = client.post(
            "/api/v1/sprints/sprint123/topics",
            json={"body": long_body},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 422
    
    def test_create_topic_without_auth(self, sample_topic_body):
        """Test creating topic without authentication"""
        response = client.post(
            "/api/v1/sprints/sprint123/topics",
            json={"body": sample_topic_body}
        )
        
        assert response.status_code == 401
    
    def test_create_topic_rate_limited(self, mock_firestore, valid_session_token, sample_topic_body):
        """Test rate limiting on topic creation"""
        # Mock rate limit exceeded
        recent_topics = [MagicMock() for _ in range(3)]
        for topic in recent_topics:
            topic.to_dict.return_value = {"created_at": datetime.utcnow()}
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.where.return_value.stream.return_value = recent_topics
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics",
            json={"body": sample_topic_body},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 429


class TestTopicListing:
    """Test topic listing endpoint"""
    
    def test_list_topics_empty(self, mock_firestore):
        """Test listing topics when none exist"""
        mock_firestore.collection.return_value.document.return_value.collection.return_value.order_by.return_value.stream.return_value = []
        
        response = client.get("/api/v1/sprints/sprint123/topics")
        
        assert response.status_code == 200
        data = response.json()
        assert data["topics"] == []
        assert data["total_count"] == 0
    
    def test_list_topics_with_data(self, mock_firestore):
        """Test listing topics with existing data"""
        mock_topics = []
        for i in range(3):
            mock_doc = MagicMock()
            mock_doc.id = f"topic{i}"
            mock_doc.to_dict.return_value = {
                "participant_id": f"participant{i}",
                "body": "x" * 250,
                "support_count": i,
                "is_archived": False,
                "is_removed": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "last_activity_at": datetime.utcnow()
            }
            mock_topics.append(mock_doc)
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.order_by.return_value.stream.return_value = mock_topics
        
        # Mock participant pseudonyms
        mock_participant_doc = MagicMock()
        mock_participant_doc.exists = True
        mock_participant_doc.to_dict.return_value = {"pseudonym": "Green Porcupine"}
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_participant_doc
        
        response = client.get("/api/v1/sprints/sprint123/topics")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["topics"]) == 3
        assert data["total_count"] == 3
    
    def test_list_topics_sorted_by_support(self, mock_firestore):
        """Test listing topics sorted by support count"""
        response = client.get("/api/v1/sprints/sprint123/topics?sort_by=support_count")
        assert response.status_code == 200
    
    def test_list_topics_sorted_by_created(self, mock_firestore):
        """Test listing topics sorted by creation date"""
        response = client.get("/api/v1/sprints/sprint123/topics?sort_by=created_at")
        assert response.status_code == 200


class TestTopicSearch:
    """Test topic search endpoint"""
    
    def test_search_topics_with_results(self, mock_firestore):
        """Test searching topics with matching results"""
        mock_topics = []
        mock_doc = MagicMock()
        mock_doc.id = "topic1"
        mock_doc.to_dict.return_value = {
            "participant_id": "participant1",
            "body": "This topic contains the search keyword testing",
            "support_count": 5,
            "is_archived": False,
            "is_removed": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_activity_at": datetime.utcnow()
        }
        mock_topics.append(mock_doc)
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.order_by.return_value.stream.return_value = mock_topics
        
        # Mock participant pseudonym
        mock_participant_doc = MagicMock()
        mock_participant_doc.exists = True
        mock_participant_doc.to_dict.return_value = {"pseudonym": "Green Porcupine"}
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_participant_doc
        
        response = client.get("/api/v1/sprints/sprint123/topics/search?q=testing")
        
        assert response.status_code == 200
        data = response.json()
        assert data["query"] == "testing"
        assert data["result_count"] >= 0
    
    def test_search_topics_no_results(self, mock_firestore):
        """Test searching topics with no matches"""
        mock_firestore.collection.return_value.document.return_value.collection.return_value.order_by.return_value.stream.return_value = []
        
        response = client.get("/api/v1/sprints/sprint123/topics/search?q=nonexistent")
        
        assert response.status_code == 200
        data = response.json()
        assert data["result_count"] == 0


class TestDuplicateDetection:
    """Test duplicate detection endpoint"""
    
    def test_check_duplicates_with_similar(self, mock_firestore, valid_session_token):
        """Test duplicate detection with similar topics"""
        sample_body = "x" * 250
        
        mock_topics = []
        mock_doc = MagicMock()
        mock_doc.id = "topic1"
        mock_doc.to_dict.return_value = {
            "participant_id": "participant1",
            "body": sample_body,
            "support_count": 5,
            "is_archived": False,
            "is_removed": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_activity_at": datetime.utcnow()
        }
        mock_topics.append(mock_doc)
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.order_by.return_value.stream.return_value = mock_topics
        
        # Mock participant pseudonym
        mock_participant_doc = MagicMock()
        mock_participant_doc.exists = True
        mock_participant_doc.to_dict.return_value = {"pseudonym": "Green Porcupine"}
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_participant_doc
        
        response = client.post(
            f"/api/v1/sprints/sprint123/topics/check-duplicates?body={sample_body}",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "similar_topics" in data
        assert "has_duplicates" in data
    
    def test_check_duplicates_without_auth(self):
        """Test duplicate detection without authentication"""
        sample_body = "x" * 250
        
        response = client.post(
            f"/api/v1/sprints/sprint123/topics/check-duplicates?body={sample_body}"
        )
        
        assert response.status_code == 401


class TestCharacterCount:
    """Test character count endpoint"""
    
    def test_character_count_too_short(self):
        """Test character count for text that's too short"""
        response = client.get("/api/v1/sprints/sprint123/topics/character-count?text=Short")
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 5
        assert data["label"] == "Write more please"
        assert data["can_submit"] == False
    
    def test_character_count_perfect(self):
        """Test character count for perfect length"""
        text = "x" * 350
        response = client.get(f"/api/v1/sprints/sprint123/topics/character-count?text={text}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 350
        assert data["label"] == "Perfect"
        assert data["can_submit"] == True
    
    def test_character_count_too_long(self):
        """Test character count for text that's too long"""
        text = "x" * 550
        response = client.get(f"/api/v1/sprints/sprint123/topics/character-count?text={text}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 550
        assert data["label"] == "Cannot write more"
        assert data["can_submit"] == False


class TestGetTopic:
    """Test get single topic endpoint"""
    
    def test_get_topic_success(self, mock_firestore):
        """Test getting a specific topic"""
        mock_doc = MagicMock()
        mock_doc.exists = True
        mock_doc.id = "topic123"
        mock_doc.to_dict.return_value = {
            "participant_id": "participant123",
            "body": "x" * 250,
            "support_count": 5,
            "is_archived": False,
            "is_removed": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_activity_at": datetime.utcnow()
        }
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_doc
        
        # Mock participant pseudonym
        mock_participant_doc = MagicMock()
        mock_participant_doc.exists = True
        mock_participant_doc.to_dict.return_value = {"pseudonym": "Green Porcupine"}
        
        response = client.get("/api/v1/sprints/sprint123/topics/topic123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["topic_id"] == "topic123"
    
    def test_get_topic_not_found(self, mock_firestore):
        """Test getting a non-existent topic"""
        mock_doc = MagicMock()
        mock_doc.exists = False
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_doc
        
        response = client.get("/api/v1/sprints/sprint123/topics/nonexistent")
        
        assert response.status_code == 404
