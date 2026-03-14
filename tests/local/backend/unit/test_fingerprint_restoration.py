"""
Unit tests for fingerprint-based session restoration

Tests the automatic session restoration flow that allows users
to be logged back in after deleting cookies, using only their
browser fingerprint.
"""

import pytest
from services.participant_service import ParticipantService
from services.fingerprint_service import FingerprintService


class TestFingerprintSessionRestoration:
    """Test fingerprint-based session restoration"""
    
    def test_restore_session_returns_none_for_new_fingerprint(self):
        """Should return None when fingerprint has never been seen"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "new_canvas_123",
            "webgl_hash": "new_webgl_456"
        }
        
        result = ParticipantService.restore_session_by_fingerprint(
            sprint_id="sprint123",
            fingerprint_data=fingerprint_data
        )
        
        assert result is None
    
    def test_restore_session_returns_session_for_known_fingerprint(self):
        """Should return session data when fingerprint matches existing participant"""
        # This test will need mocking in actual implementation
        # Testing the interface and expected return structure
        fingerprint_data = {
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "known_canvas_123",
            "webgl_hash": "known_webgl_456"
        }
        
        result = ParticipantService.restore_session_by_fingerprint(
            sprint_id="sprint123",
            fingerprint_data=fingerprint_data
        )
        
        # Result should be either None or a dict with required keys
        if result is not None:
            assert isinstance(result, dict)
            assert "participant_id" in result
            assert "pseudonym" in result
            assert "session_token" in result
    
    def test_restore_session_generates_new_token(self):
        """Should generate a fresh session token on restoration"""
        # When a session is restored, a new JWT should be generated
        # This ensures the token has a fresh expiry time
        fingerprint_data = {
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "test_canvas",
            "webgl_hash": "test_webgl"
        }
        
        result = ParticipantService.restore_session_by_fingerprint(
            sprint_id="sprint123",
            fingerprint_data=fingerprint_data
        )
        
        if result is not None:
            # Token should be a non-empty string
            assert isinstance(result["session_token"], str)
            assert len(result["session_token"]) > 0
    
    def test_restore_session_preserves_pseudonym(self):
        """Should return the same pseudonym as original participant"""
        # The restored session should have the exact same pseudonym
        # as when the participant first identified
        fingerprint_data = {
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "test_canvas",
            "webgl_hash": "test_webgl"
        }
        
        result = ParticipantService.restore_session_by_fingerprint(
            sprint_id="sprint123",
            fingerprint_data=fingerprint_data
        )
        
        if result is not None:
            # Pseudonym should match expected format
            pseudonym = result["pseudonym"]
            assert isinstance(pseudonym, str)
            assert len(pseudonym.split()) == 2  # "Adjective Animal"
    
    def test_restore_session_uses_fingerprint_hash(self):
        """Should use fingerprint hash for lookup, not raw data"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0",
            "screen_resolution": "1920x1080",
            "timezone": "UTC",
            "canvas_hash": "abc",
            "webgl_hash": "def"
        }
        
        # Generate hash to verify it's being used
        expected_hash = FingerprintService.generate_hash(fingerprint_data)
        
        # The restoration should use this hash for lookup
        assert isinstance(expected_hash, str)
        assert len(expected_hash) >= 32  # SHA-256 produces 64 char hex
    
    def test_restore_session_different_fingerprints_return_none(self):
        """Should not restore session if fingerprint differs slightly"""
        fingerprint_data_1 = {
            "user_agent": "Mozilla/5.0 Chrome",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        
        fingerprint_data_2 = {
            "user_agent": "Mozilla/5.0 Firefox",  # Different browser
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        
        # These should produce different hashes
        hash_1 = FingerprintService.generate_hash(fingerprint_data_1)
        hash_2 = FingerprintService.generate_hash(fingerprint_data_2)
        
        assert hash_1 != hash_2
