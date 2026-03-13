"""
Sprint 1 UAT - Authentication Tokens

Validates token generation and validation:
- Admin token generation (256-bit entropy)
- Admin token hashing (bcrypt)
- Admin token validation
- Session token generation (JWT)
- Session token validation
- Token expiration

Related:
- Functional Spec: Section 6.3 (Admin Link Security)
- Functional Spec: Section 7.5 (Session Persistence)
"""

import os
import re
import pytest
import requests


API_BASE_URL = os.getenv("STAGING_URL", "http://localhost:8000")


class TestAdminTokens:
    """Test admin token generation and validation"""

    def test_generates_admin_token_with_sufficient_entropy(self):
        """Admin token has sufficient entropy (256-bit)"""
        response = requests.post(f"{API_BASE_URL}/api/v1/auth/admin-token/generate")
        assert response.status_code == 200
        
        data = response.json()
        admin_token = data["token"]
        admin_token_hash = data["token_hash"]
        
        # Token should be at least 32 characters (256 bits)
        assert admin_token is not None
        assert len(admin_token) >= 32
        
        # Token should be alphanumeric
        assert re.match(r"^[a-zA-Z0-9]+$", admin_token)
        
        # Store for next tests
        self.admin_token = admin_token
        self.admin_token_hash = admin_token_hash

    def test_hashes_admin_token_with_bcrypt(self):
        """Admin token is hashed with bcrypt"""
        response = requests.post(f"{API_BASE_URL}/api/v1/auth/admin-token/generate")
        assert response.status_code == 200
        
        data = response.json()
        admin_token_hash = data["token_hash"]
        
        # Hash should start with bcrypt prefix
        assert admin_token_hash is not None
        assert re.match(r"^\$2[aby]\$", admin_token_hash)

    def test_validates_correct_admin_token(self):
        """Correct admin token validates successfully"""
        # Generate token first
        gen_response = requests.post(f"{API_BASE_URL}/api/v1/auth/admin-token/generate")
        gen_data = gen_response.json()
        
        # Validate it
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/admin-token/validate",
            json={
                "token": gen_data["token"],
                "token_hash": gen_data["token_hash"]
            }
        )
        assert response.status_code == 200
        assert response.json()["valid"] is True

    def test_rejects_incorrect_admin_token(self):
        """Incorrect admin token is rejected"""
        # Generate token first
        gen_response = requests.post(f"{API_BASE_URL}/api/v1/auth/admin-token/generate")
        gen_data = gen_response.json()
        
        # Try with wrong token
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/admin-token/validate",
            json={
                "token": "wrong-token-12345678901234567890",
                "token_hash": gen_data["token_hash"]
            }
        )
        assert response.status_code == 200
        assert response.json()["valid"] is False


class TestSessionTokens:
    """Test session token generation and validation"""

    def test_generates_jwt_session_token(self):
        """Session token is a valid JWT"""
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/generate",
            json={
                "participant_id": "test-participant-123",
                "sprint_id": "test-sprint-123"
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        session_token = data["token"]
        
        # JWT should have 3 parts separated by dots
        assert session_token is not None
        assert len(session_token.split(".")) == 3

    def test_validates_correct_session_token(self):
        """Correct session token validates successfully"""
        test_participant_id = "test-participant-123"
        
        # Generate token
        gen_response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/generate",
            json={
                "participant_id": test_participant_id,
                "sprint_id": "test-sprint-123"
            }
        )
        session_token = gen_response.json()["token"]
        
        # Validate it
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/validate",
            json={"token": session_token}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is True
        assert data["participant_id"] == test_participant_id

    def test_rejects_tampered_session_token(self):
        """Tampered session token is rejected"""
        # Generate token
        gen_response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/generate",
            json={
                "participant_id": "test-participant-123",
                "sprint_id": "test-sprint-123"
            }
        )
        session_token = gen_response.json()["token"]
        
        # Tamper with the token
        tampered_token = session_token[:-5] + "XXXXX"
        
        # Try to validate
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/validate",
            json={"token": tampered_token}
        )
        assert response.status_code == 200
        assert response.json()["valid"] is False

    def test_rejects_expired_session_token(self):
        """Expired session token is rejected"""
        # Generate token that expires immediately
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/generate",
            json={
                "participant_id": "test-participant-123",
                "sprint_id": "test-sprint-123",
                "expires_in_seconds": -1  # Already expired
            }
        )
        assert response.status_code == 200
        expired_token = response.json()["token"]
        
        # Try to validate
        validate_response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/session-token/validate",
            json={"token": expired_token}
        )
        assert validate_response.status_code == 200
        data = validate_response.json()
        assert data["valid"] is False
        assert "expired" in data.get("error", "").lower()
