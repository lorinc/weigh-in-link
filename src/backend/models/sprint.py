"""
Sprint data model and validation.

Represents a weigh-in sprint with all configuration and metadata.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class SprintCreate(BaseModel):
    """Request model for creating a new sprint."""
    title: str = Field(..., min_length=1, max_length=100)
    welcome_message: str = Field(..., min_length=1, max_length=500)
    starts_at: datetime
    ends_at: datetime
    support_budget: int = Field(default=5, ge=1, le=10)
    email_verification_required: bool = Field(default=False)

    @field_validator('ends_at')
    @classmethod
    def validate_end_after_start(cls, v, info):
        if 'starts_at' in info.data and v <= info.data['starts_at']:
            raise ValueError('end date must be after start date')
        return v


class SprintUpdate(BaseModel):
    """Request model for updating a sprint."""
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    welcome_message: Optional[str] = Field(None, min_length=1, max_length=500)
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    support_budget: Optional[int] = Field(None, ge=1, le=10)
    email_verification_required: Optional[bool] = None
    admin_token: str = Field(..., description="Admin token for authorization")


class SprintResponse(BaseModel):
    """Response model for sprint data (public view)."""
    sprint_id: str
    title: str
    welcome_message: str
    starts_at: datetime
    ends_at: datetime
    support_budget: int
    email_verification_required: bool
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class SprintCreateResponse(BaseModel):
    """Response model for sprint creation."""
    sprint_id: str
    admin_token: str
    public_url: str
    admin_url: str
