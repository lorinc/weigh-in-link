"""
Topic data model and validation.

Represents a topic in a weigh-in sprint.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class TopicCreate(BaseModel):
    """Request model for creating a new topic."""
    body: str = Field(..., min_length=200, max_length=500)
    
    @field_validator('body')
    @classmethod
    def validate_body(cls, v):
        if not v or not v.strip():
            raise ValueError('Topic body cannot be empty')
        stripped = v.strip()
        if len(stripped) < 200:
            raise ValueError('Topic must be at least 200 characters')
        if len(stripped) > 500:
            raise ValueError('Topic cannot exceed 500 characters')
        return stripped


class TopicResponse(BaseModel):
    """Response model for topic data."""
    topic_id: str
    participant_id: str
    pseudonym: str
    body: str
    support_count: int
    is_archived: bool
    is_removed: bool
    created_at: datetime
    updated_at: datetime
    last_activity_at: datetime
    duplicate_of_topic_id: Optional[str] = None
    duplicate_flag_explanation: Optional[str] = None


class TopicListResponse(BaseModel):
    """Response model for topic list."""
    topics: list[TopicResponse]
    total_count: int


class TopicSearchRequest(BaseModel):
    """Request model for topic search."""
    query: str = Field(..., min_length=1, max_length=200)


class TopicSearchResponse(BaseModel):
    """Response model for topic search results."""
    topics: list[TopicResponse]
    query: str
    result_count: int


class TopicSimilarityResponse(BaseModel):
    """Response model for similar topics."""
    topic_id: str
    body: str
    support_count: int
    similarity_score: float
    pseudonym: str


class TopicDuplicateCheckResponse(BaseModel):
    """Response model for duplicate detection."""
    similar_topics: list[TopicSimilarityResponse]
    has_duplicates: bool


class CharacterCountResponse(BaseModel):
    """Response model for character count feedback."""
    count: int
    label: str
    can_submit: bool
    
    @staticmethod
    def from_count(count: int) -> 'CharacterCountResponse':
        """Generate response from character count."""
        if count < 200:
            return CharacterCountResponse(
                count=count,
                label="Write more please",
                can_submit=False
            )
        elif count < 300:
            return CharacterCountResponse(
                count=count,
                label="Short, but okay",
                can_submit=True
            )
        elif count <= 400:
            return CharacterCountResponse(
                count=count,
                label="Perfect",
                can_submit=True
            )
        elif count <= 475:
            return CharacterCountResponse(
                count=count,
                label="Bit wordy",
                can_submit=True
            )
        elif count <= 500:
            return CharacterCountResponse(
                count=count,
                label="Too much",
                can_submit=True
            )
        else:
            return CharacterCountResponse(
                count=count,
                label="Cannot write more",
                can_submit=False
            )
