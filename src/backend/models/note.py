"""
Note data model and validation.

Represents participant and creator notes on topics.
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class NoteCreate(BaseModel):
    """Request model for creating a note."""
    body: str = Field(..., max_length=300)
    
    @field_validator('body')
    @classmethod
    def validate_body(cls, v):
        if not v or not v.strip():
            raise ValueError('Note body cannot be empty')
        stripped = v.strip()
        if len(stripped) > 300:
            raise ValueError('Note cannot exceed 300 characters')
        return stripped


class NoteUpdate(BaseModel):
    """Request model for updating a note."""
    body: str = Field(..., max_length=300)
    
    @field_validator('body')
    @classmethod
    def validate_body(cls, v):
        if not v or not v.strip():
            raise ValueError('Note body cannot be empty')
        stripped = v.strip()
        if len(stripped) > 300:
            raise ValueError('Note cannot exceed 300 characters')
        return stripped


class ParticipantNoteResponse(BaseModel):
    """Response model for participant note."""
    participant_id: str
    pseudonym: str
    body: str
    created_at: datetime
    updated_at: datetime
    edit_count: int
    is_removed: bool = False


class CreatorNoteResponse(BaseModel):
    """Response model for creator note."""
    note_id: str
    body: str
    created_at: datetime
    updated_at: datetime


class TopicNotesResponse(BaseModel):
    """Response model for all notes on a topic."""
    creator_notes: List[CreatorNoteResponse]
    participant_notes: List[ParticipantNoteResponse]
    total_count: int


class NoteDraftSave(BaseModel):
    """Request model for saving draft note to session."""
    body: str = Field(..., max_length=300)


class NoteDraftResponse(BaseModel):
    """Response model for draft note."""
    body: str
    saved_at: Optional[datetime] = None
