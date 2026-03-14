"""
Support allocation data model and validation.

Represents support allocations in a weigh-in sprint.
"""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field, field_validator


class SupportAdd(BaseModel):
    """Request model for adding supports to a topic."""
    support_count: int = Field(..., ge=1, le=2)
    
    @field_validator('support_count')
    @classmethod
    def validate_support_count(cls, v):
        if v < 1 or v > 2:
            raise ValueError('Support count must be 1 or 2')
        return v


class SupportRemove(BaseModel):
    """Request model for removing supports from a topic."""
    support_count: int = Field(..., ge=1, le=2)
    
    @field_validator('support_count')
    @classmethod
    def validate_support_count(cls, v):
        if v < 1 or v > 2:
            raise ValueError('Support count must be 1 or 2')
        return v


class SupportAllocationResponse(BaseModel):
    """Response model for support allocation on a topic."""
    topic_id: str
    support_count: int
    topic_support_count: int


class SupportBudgetResponse(BaseModel):
    """Response model for participant's support budget."""
    total_budget: int
    allocated: int
    remaining: int


class ParticipantSupportAllocation(BaseModel):
    """Model for participant's support allocation on a topic."""
    topic_id: str
    support_count: int
    created_at: datetime
    updated_at: datetime


class ParticipantSupportsResponse(BaseModel):
    """Response model for all participant support allocations."""
    allocations: List[ParticipantSupportAllocation]
    total_allocated: int
