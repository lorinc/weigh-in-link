"""
Integration tests for notes API endpoints

Tests the complete notes system flow including:
- Participant note creation
- Participant note editing
- Creator note creation
- Creator note editing
- Note display and ordering
- Session persistence for unsaved notes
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
def valid_admin_token():
    """Mock valid admin token"""
    # TODO: Update when admin auth is implemented
    yield "Bearer admin_token"


@pytest.fixture
def mock_sprint():
    """Mock sprint data"""
    return {
        "title": "Test Sprint",
        "starts_at": datetime.utcnow(),
        "ends_at": datetime(2026, 12, 31),
        "is_archived": False
    }


class TestParticipantNoteCreation:
    """Test participant note creation"""
    
    def test_create_note_success(self, mock_firestore, valid_session_token, mock_sprint):
        """Test successfully creating a participant note"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = False
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "This is my note with some context and details."},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["body"] == "This is my note with some context and details."
        assert data["participant_id"] == "participant123"
        assert data["edit_count"] == 0
    
    def test_create_note_max_length(self, mock_firestore, valid_session_token, mock_sprint):
        """Test creating note at maximum length (300 chars)"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = False
        
        note_body = "a" * 300
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": note_body},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 201
    
    def test_create_note_exceeds_max_length(self, valid_session_token):
        """Test cannot create note exceeding 300 characters"""
        note_body = "a" * 301
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": note_body},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 422
    
    def test_create_note_already_exists(self, mock_firestore, valid_session_token, mock_sprint):
        """Test cannot create second note on same topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = True
        mock_note_doc.to_dict.return_value = {
            "body": "Existing note",
            "edit_count": 0
        }
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "Second note attempt"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "already has a note" in response.json()["detail"]
    
    def test_create_note_sprint_closed(self, mock_firestore, valid_session_token):
        """Test cannot create note when sprint is closed"""
        # Mock closed sprint
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = {
            "title": "Test Sprint",
            "starts_at": datetime(2026, 1, 1),
            "ends_at": datetime(2026, 1, 15),  # Past date
            "is_archived": False
        }
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "Note on closed sprint"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 400
        assert "Sprint is closed" in response.json()["detail"]


class TestParticipantNoteEditing:
    """Test participant note editing"""
    
    def test_edit_note_success(self, mock_firestore, valid_session_token, mock_sprint):
        """Test successfully editing own note"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = True
        mock_note_doc.to_dict.return_value = {
            "body": "Original note",
            "edit_count": 0,
            "created_at": datetime.utcnow()
        }
        
        response = client.put(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "Updated note with new information"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["body"] == "Updated note with new information"
        assert data["edit_count"] == 1
    
    def test_edit_note_multiple_times(self, mock_firestore, valid_session_token, mock_sprint):
        """Test editing note multiple times increments edit count"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing note with previous edits
        mock_note_doc = MagicMock()
        mock_note_doc.exists = True
        mock_note_doc.to_dict.return_value = {
            "body": "Previously edited note",
            "edit_count": 3,
            "created_at": datetime.utcnow()
        }
        
        response = client.put(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "Another edit"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["edit_count"] == 4
    
    def test_edit_note_does_not_exist(self, mock_firestore, valid_session_token, mock_sprint):
        """Test cannot edit note that doesn't exist"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = False
        
        response = client.put(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "Trying to edit non-existent note"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 404
        assert "Note not found" in response.json()["detail"]


class TestCreatorNotes:
    """Test creator note functionality"""
    
    def test_create_creator_note_success(self, mock_firestore, valid_admin_token, mock_sprint):
        """Test creator can add note to any topic"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/creator-notes",
            json={"body": "Creator's note acknowledging this topic"},
            headers={"Authorization": valid_admin_token}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["body"] == "Creator's note acknowledging this topic"
        assert "note_id" in data
    
    def test_edit_creator_note_success(self, mock_firestore, valid_admin_token, mock_sprint):
        """Test creator can edit their own note"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock existing creator note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = True
        mock_note_doc.to_dict.return_value = {
            "body": "Original creator note",
            "created_at": datetime.utcnow()
        }
        
        response = client.put(
            "/api/v1/sprints/sprint123/topics/topic123/creator-notes/note123",
            json={"body": "Updated creator note"},
            headers={"Authorization": valid_admin_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["body"] == "Updated creator note"
    
    def test_creator_note_after_sprint_closed(self, mock_firestore, valid_admin_token):
        """Test creator can add notes even after sprint closes"""
        # Mock closed sprint
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = {
            "title": "Test Sprint",
            "starts_at": datetime(2026, 1, 1),
            "ends_at": datetime(2026, 1, 15),  # Past date
            "is_archived": False
        }
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/creator-notes",
            json={"body": "Creator note after sprint closed"},
            headers={"Authorization": valid_admin_token}
        )
        
        assert response.status_code == 201


class TestListNotes:
    """Test listing notes for a topic"""
    
    def test_list_notes_with_random_order(self, mock_firestore, valid_session_token, mock_sprint):
        """Test notes are returned in random order"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock participant notes
        mock_note_1 = MagicMock()
        mock_note_1.id = "participant1"
        mock_note_1.to_dict.return_value = {
            "body": "First note",
            "created_at": datetime(2026, 1, 1, 10, 0),
            "updated_at": datetime(2026, 1, 1, 10, 0),
            "edit_count": 0,
            "is_removed": False
        }
        
        mock_note_2 = MagicMock()
        mock_note_2.id = "participant2"
        mock_note_2.to_dict.return_value = {
            "body": "Second note",
            "created_at": datetime(2026, 1, 1, 11, 0),
            "updated_at": datetime(2026, 1, 1, 11, 0),
            "edit_count": 0,
            "is_removed": False
        }
        
        mock_note_3 = MagicMock()
        mock_note_3.id = "participant3"
        mock_note_3.to_dict.return_value = {
            "body": "Third note",
            "created_at": datetime(2026, 1, 1, 12, 0),
            "updated_at": datetime(2026, 1, 1, 12, 0),
            "edit_count": 0,
            "is_removed": False
        }
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = [
            mock_note_1, mock_note_2, mock_note_3
        ]
        
        # Mock creator notes
        mock_creator_note = MagicMock()
        mock_creator_note.id = "creator_note_1"
        mock_creator_note.to_dict.return_value = {
            "body": "Creator's note",
            "created_at": datetime(2026, 1, 1, 9, 0),
            "updated_at": datetime(2026, 1, 1, 9, 0)
        }
        
        response = client.get(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Creator note should be first (pinned)
        assert data["creator_notes"][0]["body"] == "Creator's note"
        
        # Participant notes should be present (order will be random)
        assert len(data["participant_notes"]) == 3
        note_bodies = [note["body"] for note in data["participant_notes"]]
        assert "First note" in note_bodies
        assert "Second note" in note_bodies
        assert "Third note" in note_bodies
    
    def test_list_notes_excludes_removed(self, mock_firestore, valid_session_token, mock_sprint):
        """Test removed notes are not included in list"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock participant notes (one removed)
        mock_note_1 = MagicMock()
        mock_note_1.id = "participant1"
        mock_note_1.to_dict.return_value = {
            "body": "Active note",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "edit_count": 0,
            "is_removed": False
        }
        
        mock_note_2 = MagicMock()
        mock_note_2.id = "participant2"
        mock_note_2.to_dict.return_value = {
            "body": "Removed note",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "edit_count": 0,
            "is_removed": True,
            "removal_reason": "Conduct violation"
        }
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = [
            mock_note_1, mock_note_2
        ]
        
        response = client.get(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Only active note should be returned
        assert len(data["participant_notes"]) == 1
        assert data["participant_notes"][0]["body"] == "Active note"


class TestNoteSessionPersistence:
    """Test session persistence for unsaved notes"""
    
    def test_save_draft_note_to_session(self, valid_session_token):
        """Test saving draft note to session storage"""
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes/draft",
            json={"body": "Unsaved draft note"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["saved"] == True
    
    def test_retrieve_draft_note_from_session(self, valid_session_token):
        """Test retrieving draft note from session storage"""
        # First save a draft
        client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes/draft",
            json={"body": "Unsaved draft note"},
            headers={"Authorization": valid_session_token}
        )
        
        # Then retrieve it
        response = client.get(
            "/api/v1/sprints/sprint123/topics/topic123/notes/draft",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["body"] == "Unsaved draft note"
    
    def test_clear_draft_note_after_save(self, mock_firestore, valid_session_token, mock_sprint):
        """Test draft is cleared after successful note creation"""
        # Mock sprint data
        mock_sprint_doc = MagicMock()
        mock_sprint_doc.exists = True
        mock_sprint_doc.to_dict.return_value = mock_sprint
        mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
        
        # Mock topic exists
        mock_topic_doc = MagicMock()
        mock_topic_doc.exists = True
        mock_topic_doc.to_dict.return_value = {
            "is_archived": False,
            "is_removed": False
        }
        
        # Mock no existing note
        mock_note_doc = MagicMock()
        mock_note_doc.exists = False
        
        # Save draft first
        client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes/draft",
            json={"body": "Draft to be saved"},
            headers={"Authorization": valid_session_token}
        )
        
        # Create actual note
        response = client.post(
            "/api/v1/sprints/sprint123/topics/topic123/notes",
            json={"body": "Draft to be saved"},
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 201
        
        # Draft should be cleared
        response = client.get(
            "/api/v1/sprints/sprint123/topics/topic123/notes/draft",
            headers={"Authorization": valid_session_token}
        )
        
        assert response.status_code == 404
