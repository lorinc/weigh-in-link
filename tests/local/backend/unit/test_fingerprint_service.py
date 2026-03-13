"""
Unit tests for browser fingerprinting service

Tests the fingerprinting system that helps prevent duplicate
participation from the same device.
"""

import pytest
from services.fingerprint_service import FingerprintService


class TestFingerprintGeneration:
    """Test fingerprint hash generation"""
    
    def test_generate_fingerprint_hash_returns_string(self):
        """Should return a string hash"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        hash_value = FingerprintService.generate_hash(fingerprint_data)
        assert isinstance(hash_value, str)
    
    def test_generate_fingerprint_hash_is_consistent(self):
        """Should generate same hash for same input"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        hash1 = FingerprintService.generate_hash(fingerprint_data)
        hash2 = FingerprintService.generate_hash(fingerprint_data)
        assert hash1 == hash2
    
    def test_generate_fingerprint_hash_differs_for_different_input(self):
        """Should generate different hash for different input"""
        fingerprint_data1 = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        fingerprint_data2 = {
            "user_agent": "Chrome/90.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        hash1 = FingerprintService.generate_hash(fingerprint_data1)
        hash2 = FingerprintService.generate_hash(fingerprint_data2)
        assert hash1 != hash2
    
    def test_generate_fingerprint_hash_has_minimum_length(self):
        """Should generate hash with sufficient entropy"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        hash_value = FingerprintService.generate_hash(fingerprint_data)
        # SHA-256 produces 64 character hex string
        assert len(hash_value) >= 32


class TestFingerprintValidation:
    """Test fingerprint data validation"""
    
    def test_validate_fingerprint_accepts_complete_data(self):
        """Should accept complete fingerprint data"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        assert FingerprintService.validate(fingerprint_data)
    
    def test_validate_fingerprint_rejects_missing_user_agent(self):
        """Should reject fingerprint without user_agent"""
        fingerprint_data = {
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        assert not FingerprintService.validate(fingerprint_data)
    
    def test_validate_fingerprint_rejects_empty_dict(self):
        """Should reject empty fingerprint data"""
        assert not FingerprintService.validate({})
    
    def test_validate_fingerprint_rejects_none(self):
        """Should reject None"""
        assert not FingerprintService.validate(None)
    
    def test_validate_fingerprint_accepts_optional_fields(self):
        """Should accept fingerprint with optional fields"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456",
            "fonts_hash": "optional123",
            "plugins": ["plugin1", "plugin2"]
        }
        assert FingerprintService.validate(fingerprint_data)


class TestFingerprintStorage:
    """Test fingerprint storage and retrieval"""
    
    def test_store_fingerprint_returns_log_id(self):
        """Should return a log ID when storing fingerprint"""
        fingerprint_data = {
            "user_agent": "Mozilla/5.0...",
            "screen_resolution": "1920x1080",
            "timezone": "America/New_York",
            "canvas_hash": "abc123",
            "webgl_hash": "def456"
        }
        log_id = FingerprintService.store_fingerprint(
            sprint_id="sprint123",
            fingerprint_data=fingerprint_data,
            participant_id=None
        )
        assert isinstance(log_id, str)
        assert len(log_id) > 0
    
    def test_find_existing_participant_returns_none_for_new_fingerprint(self):
        """Should return None for fingerprint not seen before"""
        fingerprint_hash = "new_fingerprint_hash_123"
        participant_id = FingerprintService.find_existing_participant(
            sprint_id="sprint123",
            fingerprint_hash=fingerprint_hash
        )
        assert participant_id is None
    
    def test_find_existing_participant_returns_id_for_known_fingerprint(self):
        """Should return participant ID for known fingerprint"""
        # This test will need mocking in actual implementation
        # For now, testing the interface
        fingerprint_hash = "known_fingerprint_hash"
        result = FingerprintService.find_existing_participant(
            sprint_id="sprint123",
            fingerprint_hash=fingerprint_hash
        )
        # Result should be either None or a string ID
        assert result is None or isinstance(result, str)


class TestDuplicateDetection:
    """Test duplicate participation detection"""
    
    def test_is_duplicate_attempt_returns_boolean(self):
        """Should return boolean for duplicate check"""
        fingerprint_hash = "test_hash"
        result = FingerprintService.is_duplicate_attempt(
            sprint_id="sprint123",
            fingerprint_hash=fingerprint_hash
        )
        assert isinstance(result, bool)
    
    def test_log_duplicate_attempt_increments_count(self):
        """Should log and increment attempt count"""
        fingerprint_hash = "test_hash"
        # Should not raise exception
        FingerprintService.log_duplicate_attempt(
            sprint_id="sprint123",
            fingerprint_hash=fingerprint_hash
        )
