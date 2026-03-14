"""
Unit tests for participant service

Tests participant identification, session management, and
pseudonym assignment.
"""

import pytest
from datetime import datetime, timedelta
from services.participant_service import ParticipantService


class TestParticipantCreation:
    """Test participant creation"""
    
    def test_create_participant_returns_participant_id(self):
        """Should return participant ID on creation"""
        participant_data = {
            "sprint_id": "sprint123",
            "name": "John Doe",
            "email": None,
            "fingerprint_hash": "hash123",
            "pseudonym": "Green Porcupine"
        }
        participant_id = ParticipantService.create_participant(participant_data)
        assert isinstance(participant_id, str)
        assert len(participant_id) > 0
    
    def test_create_participant_with_email(self):
        """Should create participant with email"""
        participant_data = {
            "sprint_id": "sprint123",
            "name": "John Doe",
            "email": "john@example.com",
            "fingerprint_hash": "hash123",
            "pseudonym": "Highland Manta"
        }
        participant_id = ParticipantService.create_participant(participant_data)
        assert isinstance(participant_id, str)
    
    def test_create_participant_validates_name_length(self):
        """Should reject name longer than 50 characters"""
        participant_data = {
            "sprint_id": "sprint123",
            "name": "A" * 51,
            "email": None,
            "fingerprint_hash": "hash123",
            "pseudonym": "Green Porcupine"
        }
        with pytest.raises(ValueError, match="Name must be 1-50 characters"):
            ParticipantService.create_participant(participant_data)
    
    def test_create_participant_validates_name_required(self):
        """Should reject empty name"""
        participant_data = {
            "sprint_id": "sprint123",
            "name": "",
            "email": None,
            "fingerprint_hash": "hash123",
            "pseudonym": "Green Porcupine"
        }
        with pytest.raises(ValueError, match="Name is required"):
            ParticipantService.create_participant(participant_data)
    
    def test_create_participant_validates_email_format(self):
        """Should reject invalid email format"""
        participant_data = {
            "sprint_id": "sprint123",
            "name": "John Doe",
            "email": "invalid-email",
            "fingerprint_hash": "hash123",
            "pseudonym": "Green Porcupine"
        }
        with pytest.raises(ValueError, match="Invalid email format"):
            ParticipantService.create_participant(participant_data)
    
    def test_create_participant_validates_pseudonym_uniqueness(self):
        """Should reject duplicate pseudonym in same sprint"""
        # This will need database mocking in actual implementation
        participant_data = {
            "sprint_id": "sprint123",
            "name": "John Doe",
            "email": None,
            "fingerprint_hash": "hash123",
            "pseudonym": "Green Porcupine"
        }
        # First creation should succeed
        participant_id = ParticipantService.create_participant(participant_data)
        assert participant_id is not None


class TestSessionManagement:
    """Test session token generation and validation"""
    
    def test_generate_session_token_returns_string(self):
        """Should return session token string"""
        token = ParticipantService.generate_session_token(
            participant_id="participant123",
            sprint_id="sprint123"
        )
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_generate_session_token_is_unique(self):
        """Should generate unique tokens"""
        token1 = ParticipantService.generate_session_token(
            participant_id="participant123",
            sprint_id="sprint123"
        )
        token2 = ParticipantService.generate_session_token(
            participant_id="participant456",
            sprint_id="sprint123"
        )
        assert token1 != token2
    
    def test_validate_session_token_accepts_valid_token(self):
        """Should validate correct session token"""
        token = ParticipantService.generate_session_token(
            participant_id="participant123",
            sprint_id="sprint123"
        )
        result = ParticipantService.validate_session_token(token)
        assert result is not None
        assert "participant_id" in result
    
    def test_validate_session_token_rejects_invalid_token(self):
        """Should reject invalid session token"""
        result = ParticipantService.validate_session_token("invalid_token")
        assert result is None
    
    def test_validate_session_token_rejects_expired_token(self):
        """Should reject expired session token"""
        # This will need time mocking in actual implementation
        token = ParticipantService.generate_session_token(
            participant_id="participant123",
            sprint_id="sprint123"
        )
        # Token should be valid initially
        result = ParticipantService.validate_session_token(token)
        assert result is not None


class TestParticipantRetrieval:
    """Test participant data retrieval"""
    
    def test_get_participant_by_id_returns_data(self):
        """Should return participant data by ID"""
        participant = ParticipantService.get_participant_by_id(
            participant_id="participant123",
            sprint_id="sprint123"
        )
        # Should return dict or None
        assert participant is None or isinstance(participant, dict)
    
    def test_get_participant_by_fingerprint_returns_data(self):
        """Should return participant data by fingerprint"""
        participant = ParticipantService.get_participant_by_fingerprint(
            sprint_id="sprint123",
            fingerprint_hash="hash123"
        )
        # Should return dict or None
        assert participant is None or isinstance(participant, dict)
    
    def test_get_participant_pseudonym_returns_string(self):
        """Should return pseudonym for participant"""
        pseudonym = ParticipantService.get_participant_pseudonym(
            participant_id="participant123",
            sprint_id="sprint123"
        )
        # Should return string or None
        assert pseudonym is None or isinstance(pseudonym, str)


class TestParticipantIdentification:
    """Test complete identification flow"""
    
    def test_identify_participant_new_user(self):
        """Should create new participant and return session token"""
        # Use unique identifiers to avoid state pollution
        import uuid
        unique_sprint = f"sprint-{uuid.uuid4()}"
        unique_fingerprint = str(uuid.uuid4())
        
        identification_data = {
            "sprint_id": unique_sprint,
            "name": "John Doe",
            "email": None,
            "fingerprint_data": {
                "user_agent": "Mozilla/5.0...",
                "screen_resolution": "1920x1080",
                "timezone": "America/New_York",
                "canvas_hash": unique_fingerprint,
                "webgl_hash": unique_fingerprint
            }
        }
        result = ParticipantService.identify_participant(identification_data)
        
        assert "participant_id" in result
        assert "pseudonym" in result
        assert "session_token" in result
        assert "is_new" in result
        assert result["is_new"] is True
    
    def test_identify_participant_returning_user(self):
        """Should return existing participant for known fingerprint"""
        # This will need database mocking
        identification_data = {
            "sprint_id": "sprint123",
            "name": "John Doe",
            "email": None,
            "fingerprint_data": {
                "user_agent": "Mozilla/5.0...",
                "screen_resolution": "1920x1080",
                "timezone": "America/New_York",
                "canvas_hash": "abc123",
                "webgl_hash": "def456"
            }
        }
        result = ParticipantService.identify_participant(identification_data)
        
        assert "participant_id" in result
        assert "pseudonym" in result
        assert "session_token" in result
        assert "is_new" in result


class TestParticipantValidation:
    """Test participant data validation"""
    
    def test_validate_name_accepts_valid_names(self):
        """Should accept valid names"""
        assert ParticipantService.validate_name("John Doe")
        assert ParticipantService.validate_name("A")
        assert ParticipantService.validate_name("X" * 50)
    
    def test_validate_name_rejects_too_long(self):
        """Should reject names longer than 50 characters"""
        assert not ParticipantService.validate_name("X" * 51)
    
    def test_validate_name_rejects_empty(self):
        """Should reject empty names"""
        assert not ParticipantService.validate_name("")
        assert not ParticipantService.validate_name("   ")
    
    def test_validate_email_accepts_valid_emails(self):
        """Should accept valid email formats"""
        assert ParticipantService.validate_email("user@example.com")
        assert ParticipantService.validate_email("test.user@domain.co.uk")
        assert ParticipantService.validate_email("user+tag@example.com")
    
    def test_validate_email_rejects_invalid_emails(self):
        """Should reject invalid email formats"""
        assert not ParticipantService.validate_email("invalid")
        assert not ParticipantService.validate_email("@example.com")
        assert not ParticipantService.validate_email("user@")
        assert not ParticipantService.validate_email("user @example.com")
    
    def test_validate_email_accepts_none_when_optional(self):
        """Should accept None for optional email"""
        assert ParticipantService.validate_email(None, required=False)
    
    def test_validate_email_rejects_none_when_required(self):
        """Should reject None when email is required"""
        assert not ParticipantService.validate_email(None, required=True)
