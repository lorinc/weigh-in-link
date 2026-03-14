"""
Integration tests for participant API endpoints

Tests the complete participant identification flow including:
- Participant identification
- Email verification
- Session validation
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
def sample_fingerprint():
    """Sample browser fingerprint data"""
    return {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "screen_resolution": "1920x1080",
        "timezone": "America/New_York",
        "canvas_hash": "abc123def456",
        "webgl_hash": "xyz789uvw012"
    }


class TestParticipantIdentification:
    """Test participant identification endpoint"""
    
    def test_identify_new_participant(self, mock_firestore, sample_fingerprint):
        """Test identifying a new participant"""
        # Mock Firestore responses
        mock_firestore.collection.return_value.document.return_value.collection.return_value.where.return_value.limit.return_value.stream.return_value = []
        mock_firestore.collection.return_value.document.return_value.collection.return_value.stream.return_value = []
        
        mock_doc_ref = MagicMock()
        mock_doc_ref.id = "participant123"
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value = mock_doc_ref
        
        # Mock get participant
        mock_doc = MagicMock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {
            "name": "John Doe",
            "email": None,
            "email_verified": False,
            "pseudonym": "Green Porcupine",
            "fingerprint_hash": "abc123",
            "created_at": datetime.utcnow(),
            "last_seen_at": datetime.utcnow(),
            "is_revealed": False
        }
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_doc
        
        response = client.post(
            "/api/v1/sprints/sprint123/identify",
            json={
                "name": "John Doe",
                "email": None,
                "fingerprint_data": sample_fingerprint
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "participant_id" in data
        assert "pseudonym" in data
        assert "session_token" in data
        assert data["is_new"] in [True, False]
        assert data["email_verified"] == False
    
    def test_identify_returning_participant(self, mock_firestore, sample_fingerprint):
        """Test identifying a returning participant"""
        # Mock existing participant
        mock_doc = MagicMock()
        mock_doc.to_dict.return_value = {
            "name": "John Doe",
            "email": None,
            "email_verified": False,
            "pseudonym": "Green Porcupine",
            "fingerprint_hash": "abc123",
            "created_at": datetime.utcnow(),
            "last_seen_at": datetime.utcnow(),
            "is_revealed": False
        }
        mock_doc.id = "participant123"
        
        mock_firestore.collection.return_value.document.return_value.collection.return_value.where.return_value.limit.return_value.stream.return_value = [mock_doc]
        
        # Mock get participant
        mock_get_doc = MagicMock()
        mock_get_doc.exists = True
        mock_get_doc.to_dict.return_value = mock_doc.to_dict()
        mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_get_doc
        
        response = client.post(
            "/api/v1/sprints/sprint123/identify",
            json={
                "name": "John Doe",
                "email": None,
                "fingerprint_data": sample_fingerprint
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["pseudonym"] == "Green Porcupine"
    
    def test_identify_with_invalid_name(self, sample_fingerprint):
        """Test identification with invalid name"""
        response = client.post(
            "/api/v1/sprints/sprint123/identify",
            json={
                "name": "",
                "email": None,
                "fingerprint_data": sample_fingerprint
            }
        )
        
        assert response.status_code == 422
    
    def test_identify_with_invalid_email(self, sample_fingerprint):
        """Test identification with invalid email"""
        response = client.post(
            "/api/v1/sprints/sprint123/identify",
            json={
                "name": "John Doe",
                "email": "invalid-email",
                "fingerprint_data": sample_fingerprint
            }
        )
        
        assert response.status_code == 422
    
    def test_identify_with_missing_fingerprint_fields(self):
        """Test identification with incomplete fingerprint"""
        response = client.post(
            "/api/v1/sprints/sprint123/identify",
            json={
                "name": "John Doe",
                "email": None,
                "fingerprint_data": {
                    "user_agent": "Mozilla/5.0"
                }
            }
        )
        
        assert response.status_code == 422


class TestSessionValidation:
    """Test session validation endpoint"""
    
    def test_validate_session_success(self, mock_firestore):
        """Test successful session validation"""
        # Create a valid token first
        with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
            mock_validate.return_value = {
                "participant_id": "participant123",
                "sprint_id": "sprint123"
            }
            
            # Mock get participant pseudonym
            mock_doc = MagicMock()
            mock_doc.exists = True
            mock_doc.to_dict.return_value = {"pseudonym": "Green Porcupine"}
            mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = mock_doc
            
            response = client.get(
                "/api/v1/sprints/sprint123/session/validate",
                headers={"Authorization": "Bearer valid_token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["participant_id"] == "participant123"
            assert data["sprint_id"] == "sprint123"
    
    def test_validate_session_missing_token(self):
        """Test session validation without token"""
        response = client.get("/api/v1/sprints/sprint123/session/validate")
        
        assert response.status_code == 401
    
    def test_validate_session_invalid_token(self):
        """Test session validation with invalid token"""
        with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
            mock_validate.return_value = None
            
            response = client.get(
                "/api/v1/sprints/sprint123/session/validate",
                headers={"Authorization": "Bearer invalid_token"}
            )
            
            assert response.status_code == 401


class TestEmailVerification:
    """Test email verification endpoints"""
    
    def test_send_verification_code_success(self, mock_firestore):
        """Test sending verification code"""
        with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
            mock_validate.return_value = {
                "participant_id": "participant123",
                "sprint_id": "sprint123"
            }
            
            # Mock sprint document
            mock_sprint_doc = MagicMock()
            mock_sprint_doc.exists = True
            mock_sprint_doc.to_dict.return_value = {"title": "Test Sprint"}
            mock_firestore.collection.return_value.document.return_value.get.return_value = mock_sprint_doc
            
            with patch('services.email_verification_service.EmailVerificationService.check_rate_limit') as mock_rate:
                mock_rate.return_value = True
                
                with patch('services.email_verification_service.EmailVerificationService.initiate_verification') as mock_initiate:
                    mock_initiate.return_value = {
                        "verification_id": "verify123",
                        "code_sent": True
                    }
                    
                    response = client.post(
                        "/api/v1/sprints/sprint123/verify-email/send?email=test@example.com",
                        headers={"Authorization": "Bearer valid_token"}
                    )
                    
                    assert response.status_code == 200
                    data = response.json()
                    assert data["message"] == "Verification code sent"
    
    def test_send_verification_code_rate_limited(self):
        """Test rate limiting on verification code sending"""
        with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
            mock_validate.return_value = {
                "participant_id": "participant123",
                "sprint_id": "sprint123"
            }
            
            with patch('services.email_verification_service.EmailVerificationService.check_rate_limit') as mock_rate:
                mock_rate.return_value = False
                
                response = client.post(
                    "/api/v1/sprints/sprint123/verify-email/send?email=test@example.com",
                    headers={"Authorization": "Bearer valid_token"}
                )
                
                assert response.status_code == 429
    
    def test_verify_email_code_success(self, mock_firestore):
        """Test successful email verification"""
        with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
            mock_validate.return_value = {
                "participant_id": "participant123",
                "sprint_id": "sprint123"
            }
            
            with patch('services.email_verification_service.EmailVerificationService.validate_code') as mock_verify:
                mock_verify.return_value = True
                
                response = client.post(
                    "/api/v1/sprints/sprint123/verify-email/verify?email=test@example.com&code=123456",
                    headers={"Authorization": "Bearer valid_token"}
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["message"] == "Email verified successfully"
    
    def test_verify_email_code_invalid(self):
        """Test email verification with invalid code"""
        with patch('services.participant_service.ParticipantService.validate_session_token') as mock_validate:
            mock_validate.return_value = {
                "participant_id": "participant123",
                "sprint_id": "sprint123"
            }
            
            with patch('services.email_verification_service.EmailVerificationService.validate_code') as mock_verify:
                mock_verify.return_value = False
                
                response = client.post(
                    "/api/v1/sprints/sprint123/verify-email/verify?email=test@example.com&code=wrong",
                    headers={"Authorization": "Bearer valid_token"}
                )
                
                assert response.status_code == 400
