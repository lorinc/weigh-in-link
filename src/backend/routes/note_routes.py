"""
Note API routes.

Handles endpoints for participant and creator notes.
"""

from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from google.cloud import firestore

from models.note import (
    NoteCreate,
    NoteUpdate,
    ParticipantNoteResponse,
    CreatorNoteResponse,
    TopicNotesResponse
)
from services.note_service import NoteService
from services.participant_service import ParticipantService

router = APIRouter(prefix="/api/v1", tags=["notes"])


def get_participant_from_token(authorization: str, sprint_id: str) -> dict:
    """Extract and validate participant from session token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    session_data = ParticipantService.validate_session_token(token)
    
    if not session_data or session_data.get("sprint_id") != sprint_id:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")
    
    return session_data


@router.post("/sprints/{sprint_id}/topics/{topic_id}/notes", response_model=ParticipantNoteResponse, status_code=201)
async def create_participant_note(
    sprint_id: str,
    topic_id: str,
    note_data: NoteCreate,
    authorization: str = Header(None)
):
    """
    Create a participant note on a topic.
    
    Participant can only have one note per topic.
    """
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session['participant_id']
    
    db = firestore.Client()
    note_service = NoteService(db)
    
    try:
        result = note_service.create_participant_note(
            sprint_id=sprint_id,
            topic_id=topic_id,
            participant_id=participant_id,
            body=note_data.body
        )
        
        # Get participant pseudonym
        pseudonym = ParticipantService.get_participant_pseudonym(participant_id, sprint_id)
        
        return ParticipantNoteResponse(
            participant_id=result['participant_id'],
            pseudonym=pseudonym or "Unknown",
            body=result['body'],
            created_at=result['created_at'],
            updated_at=result['updated_at'],
            edit_count=result['edit_count']
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create note: {str(e)}")


@router.put("/sprints/{sprint_id}/topics/{topic_id}/notes", response_model=ParticipantNoteResponse)
async def update_participant_note(
    sprint_id: str,
    topic_id: str,
    note_data: NoteUpdate,
    authorization: str = Header(None)
):
    """
    Update a participant's note on a topic.
    """
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session['participant_id']
    
    db = firestore.Client()
    note_service = NoteService(db)
    
    try:
        result = note_service.update_participant_note(
            sprint_id=sprint_id,
            topic_id=topic_id,
            participant_id=participant_id,
            body=note_data.body
        )
        
        # Get participant pseudonym
        pseudonym = ParticipantService.get_participant_pseudonym(participant_id, sprint_id)
        
        return ParticipantNoteResponse(
            participant_id=result['participant_id'],
            pseudonym=pseudonym or "Unknown",
            body=result['body'],
            created_at=result['created_at'],
            updated_at=result['updated_at'],
            edit_count=result['edit_count']
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update note: {str(e)}")


@router.get("/sprints/{sprint_id}/topics/{topic_id}/notes", response_model=TopicNotesResponse)
async def get_topic_notes(
    sprint_id: str,
    topic_id: str
):
    """
    Get all notes for a topic.
    
    Returns creator notes (pinned at top) and participant notes (random order).
    Public endpoint - no authentication required.
    """
    db = firestore.Client()
    note_service = NoteService(db)
    
    try:
        result = note_service.get_topic_notes(sprint_id, topic_id)
        
        creator_notes = [
            CreatorNoteResponse(**note)
            for note in result['creator_notes']
        ]
        
        participant_notes = [
            ParticipantNoteResponse(**note)
            for note in result['participant_notes']
        ]
        
        return TopicNotesResponse(
            creator_notes=creator_notes,
            participant_notes=participant_notes,
            total_count=result['total_count']
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get notes: {str(e)}")


@router.post("/sprints/{sprint_id}/topics/{topic_id}/creator-notes", response_model=CreatorNoteResponse, status_code=201)
async def create_creator_note(
    sprint_id: str,
    topic_id: str,
    note_data: NoteCreate,
    authorization: str = Header(None)
):
    """
    Create a creator note on a topic.
    
    Requires admin token (creator authentication).
    """
    # TODO: Add admin token validation when admin auth is implemented
    # For now, this endpoint is not protected
    
    db = firestore.Client()
    note_service = NoteService(db)
    
    try:
        result = note_service.create_creator_note(
            sprint_id=sprint_id,
            topic_id=topic_id,
            body=note_data.body
        )
        
        return CreatorNoteResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create creator note: {str(e)}")


@router.put("/sprints/{sprint_id}/topics/{topic_id}/creator-notes/{note_id}", response_model=CreatorNoteResponse)
async def update_creator_note(
    sprint_id: str,
    topic_id: str,
    note_id: str,
    note_data: NoteUpdate,
    authorization: str = Header(None)
):
    """
    Update a creator note.
    
    Requires admin token (creator authentication).
    """
    # TODO: Add admin token validation when admin auth is implemented
    
    db = firestore.Client()
    note_service = NoteService(db)
    
    try:
        result = note_service.update_creator_note(
            sprint_id=sprint_id,
            topic_id=topic_id,
            note_id=note_id,
            body=note_data.body
        )
        
        return CreatorNoteResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update creator note: {str(e)}")
