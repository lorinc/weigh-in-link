"""
Unit tests for sprint models.
"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError
from models.sprint import SprintCreate, SprintUpdate


class TestSprintCreate:
    """Test cases for SprintCreate model."""

    def test_valid_sprint_creation(self):
        """Test creating a valid sprint."""
        now = datetime.utcnow()
        sprint = SprintCreate(
            title="Test Sprint",
            welcome_message="Welcome to the test sprint",
            starts_at=now + timedelta(days=1),
            ends_at=now + timedelta(days=8),
            support_budget=5,
            email_verification_required=False
        )
        
        assert sprint.title == "Test Sprint"
        assert sprint.support_budget == 5
        
    def test_default_support_budget(self):
        """Test default support budget is 5."""
        now = datetime.utcnow()
        sprint = SprintCreate(
            title="Test Sprint",
            welcome_message="Welcome",
            starts_at=now + timedelta(days=1),
            ends_at=now + timedelta(days=8)
        )
        
        assert sprint.support_budget == 5
        
    def test_title_too_long(self):
        """Test title validation (max 100 chars)."""
        now = datetime.utcnow()
        
        with pytest.raises(ValidationError):
            SprintCreate(
                title="x" * 101,  # Too long
                welcome_message="Welcome",
                starts_at=now + timedelta(days=1),
                ends_at=now + timedelta(days=8)
            )
            
    def test_support_budget_out_of_range(self):
        """Test support budget validation (1-10)."""
        now = datetime.utcnow()
        
        with pytest.raises(ValidationError):
            SprintCreate(
                title="Test",
                welcome_message="Welcome",
                starts_at=now + timedelta(days=1),
                ends_at=now + timedelta(days=8),
                support_budget=11  # Too high
            )
            
    def test_end_before_start(self):
        """Test end date must be after start date."""
        now = datetime.utcnow()
        
        with pytest.raises(ValidationError) as exc_info:
            SprintCreate(
                title="Test",
                welcome_message="Welcome",
                starts_at=now + timedelta(days=8),
                ends_at=now + timedelta(days=1)  # Before start
            )
        
        assert "end date must be after start date" in str(exc_info.value).lower()


class TestSprintUpdate:
    """Test cases for SprintUpdate model."""

    def test_partial_update(self):
        """Test partial update with only some fields."""
        update = SprintUpdate(
            title="Updated Title",
            admin_token="test-token-123"
        )
        
        assert update.title == "Updated Title"
        assert update.welcome_message is None
        assert update.admin_token == "test-token-123"
        
    def test_admin_token_required(self):
        """Test admin token is required for updates."""
        with pytest.raises(ValidationError):
            SprintUpdate(title="Updated Title")
