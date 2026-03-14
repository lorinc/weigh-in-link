"""
Participant data model and validation.

Represents a participant in a weigh-in sprint.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator
import re


class ParticipantIdentify(BaseModel):
    """Request model for participant identification."""
    name: str = Field(..., min_length=1, max_length=50)
    email: Optional[str] = Field(None, max_length=255)
    fingerprint_data: dict = Field(..., description="Browser fingerprint data")
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Name cannot be empty')
        if len(v.strip()) > 50:
            raise ValueError('Name must be 1-50 characters')
        return v.strip()
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        if v is None:
            return v
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v
    
    @field_validator('fingerprint_data')
    @classmethod
    def validate_fingerprint(cls, v):
        required_fields = ['user_agent', 'screen_resolution', 'timezone', 'canvas_hash', 'webgl_hash']
        for field in required_fields:
            if field not in v:
                raise ValueError(f'Missing required fingerprint field: {field}')
        return v


class ParticipantResponse(BaseModel):
    """Response model for participant data."""
    participant_id: str
    pseudonym: str
    session_token: str
    is_new: bool
    email_verified: bool = False


class ParticipantInfo(BaseModel):
    """Public participant information."""
    participant_id: str
    pseudonym: str
    created_at: datetime
    is_revealed: bool = False


class ParticipantSession(BaseModel):
    """Session token validation response."""
    participant_id: str
    sprint_id: str
    pseudonym: Optional[str] = None


class FingerprintRestore(BaseModel):
    """Request model for fingerprint-based session restoration."""
    fingerprint_data: dict = Field(..., description="Browser fingerprint data")
    
    @field_validator('fingerprint_data')
    @classmethod
    def validate_fingerprint(cls, v):
        required_fields = ['user_agent', 'screen_resolution', 'timezone', 'canvas_hash', 'webgl_hash']
        for field in required_fields:
            if field not in v:
                raise ValueError(f'Missing required fingerprint field: {field}')
        return v


class FingerprintRestoreResponse(BaseModel):
    """Response model for fingerprint-based session restoration."""
    found: bool
    participant_id: Optional[str] = None
    pseudonym: Optional[str] = None
    session_token: Optional[str] = None
