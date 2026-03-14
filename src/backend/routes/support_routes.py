"""
Support allocation API routes.

Handles endpoints for support budget, adding/removing supports, and viewing allocations.
"""

from fastapi import APIRouter, Depends, Header, HTTPException
from google.cloud import firestore

from models.support import (
    SupportAdd,
    SupportAllocationResponse,
    SupportBudgetResponse,
    ParticipantSupportsResponse,
    ParticipantSupportAllocation
)
from services.support_service import SupportService
from services.participant_service import ParticipantService

router = APIRouter(prefix="/api/v1", tags=["supports"])


def get_participant_from_token(authorization: str, sprint_id: str) -> dict:
    """Extract and validate participant from session token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    session_data = ParticipantService.validate_session_token(token)
    
    if not session_data or session_data.get("sprint_id") != sprint_id:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")
    
    return session_data


@router.get("/sprints/{sprint_id}/supports/budget", response_model=SupportBudgetResponse)
async def get_support_budget(
    sprint_id: str,
    authorization: str = Header(None)
):
    """
    Get participant's support budget information.
    
    Returns total budget, allocated supports, and remaining supports.
    """
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session['participant_id']
    
    db = firestore.Client()
    support_service = SupportService(db)
    budget_info = support_service.get_support_budget(sprint_id, participant_id)
    
    return SupportBudgetResponse(**budget_info)


@router.post("/sprints/{sprint_id}/topics/{topic_id}/supports", response_model=SupportAllocationResponse)
async def add_support(
    sprint_id: str,
    topic_id: str,
    support_data: SupportAdd,
    authorization: str = Header(None)
):
    """
    Add supports to a topic.
    
    Validates budget and per-topic cap (max 2).
    """
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session['participant_id']
    
    db = firestore.Client()
    support_service = SupportService(db)
    result = support_service.add_support(
        sprint_id=sprint_id,
        topic_id=topic_id,
        participant_id=participant_id,
        support_count=support_data.support_count
    )
    
    return SupportAllocationResponse(
        topic_id=topic_id,
        support_count=result['support_count'],
        topic_support_count=result['topic_support_count']
    )


@router.delete("/sprints/{sprint_id}/topics/{topic_id}/supports", response_model=SupportAllocationResponse)
async def remove_support(
    sprint_id: str,
    topic_id: str,
    support_count: int,
    authorization: str = Header(None)
):
    """
    Remove supports from a topic.
    
    Validates participant has allocation on topic.
    """
    if support_count < 1 or support_count > 2:
        raise HTTPException(status_code=422, detail="Support count must be 1 or 2")
    
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session['participant_id']
    
    db = firestore.Client()
    support_service = SupportService(db)
    result = support_service.remove_support(
        sprint_id=sprint_id,
        topic_id=topic_id,
        participant_id=participant_id,
        support_count=support_count
    )
    
    return SupportAllocationResponse(
        topic_id=topic_id,
        support_count=result['support_count'],
        topic_support_count=result['topic_support_count']
    )


@router.get("/sprints/{sprint_id}/supports/my-allocations", response_model=ParticipantSupportsResponse)
async def get_my_allocations(
    sprint_id: str,
    authorization: str = Header(None)
):
    """
    Get all support allocations for the authenticated participant.
    
    Returns list of topics with support counts.
    """
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session['participant_id']
    
    db = firestore.Client()
    support_service = SupportService(db)
    result = support_service.get_participant_allocations(sprint_id, participant_id)
    
    allocations = [
        ParticipantSupportAllocation(**allocation)
        for allocation in result['allocations']
    ]
    
    return ParticipantSupportsResponse(
        allocations=allocations,
        total_allocated=result['total_allocated']
    )
