"""
Unit tests for authentication service.
"""

import pytest
import jwt
from datetime import datetime, timedelta
from services.auth import AuthService


class TestAuthService:
    """Test cases for AuthService."""

    def test_generate_admin_token(self):
        """Test admin token generation."""
        token, token_hash = AuthService.generate_admin_token()
        
        # Token should be 64 characters (32 bytes hex encoded)
        assert len(token) == 64
        assert token_hash.startswith('$2b$')
        
    def test_validate_admin_token_correct(self):
        """Test admin token validation with correct token."""
        token, token_hash = AuthService.generate_admin_token()
        
        is_valid = AuthService.validate_admin_token(token, token_hash)
        assert is_valid is True
        
    def test_validate_admin_token_incorrect(self):
        """Test admin token validation with incorrect token."""
        _, token_hash = AuthService.generate_admin_token()
        wrong_token = "a" * 64
        
        is_valid = AuthService.validate_admin_token(wrong_token, token_hash)
        assert is_valid is False
        
    def test_generate_session_token(self):
        """Test session token generation."""
        participant_id = "test-participant-123"
        sprint_id = "test-sprint-456"
        
        token = AuthService.generate_session_token(participant_id, sprint_id)
        
        # JWT should have 3 parts
        assert len(token.split('.')) == 3
        
    def test_validate_session_token_correct(self):
        """Test session token validation with correct token."""
        participant_id = "test-participant-123"
        sprint_id = "test-sprint-456"
        
        token = AuthService.generate_session_token(participant_id, sprint_id)
        result = AuthService.validate_session_token(token)
        
        assert result['valid'] is True
        assert result['participant_id'] == participant_id
        assert result['sprint_id'] == sprint_id
        
    def test_validate_session_token_tampered(self):
        """Test session token validation with tampered token."""
        participant_id = "test-participant-123"
        sprint_id = "test-sprint-456"
        
        token = AuthService.generate_session_token(participant_id, sprint_id)
        tampered_token = token[:-5] + "XXXXX"
        
        result = AuthService.validate_session_token(tampered_token)
        
        assert result['valid'] is False
        assert 'error' in result
        
    def test_validate_session_token_expired(self):
        """Test session token validation with expired token."""
        participant_id = "test-participant-123"
        sprint_id = "test-sprint-456"
        
        # Generate token that expires immediately
        token = AuthService.generate_session_token(
            participant_id, 
            sprint_id, 
            expires_in_seconds=-1
        )
        
        result = AuthService.validate_session_token(token)
        
        assert result['valid'] is False
        assert 'expired' in result.get('error', '').lower()
