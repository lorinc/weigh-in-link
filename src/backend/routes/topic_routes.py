"""
Topic API routes

Handles topic creation, listing, search, and duplicate detection.
"""

from fastapi import APIRouter, HTTPException, Header, Query
from typing import Optional, List

from models.topic import (
    TopicCreate,
    TopicResponse,
    TopicListResponse,
    TopicSearchRequest,
    TopicSearchResponse,
    TopicDuplicateCheckResponse,
    TopicSimilarityResponse,
    CharacterCountResponse
)
from services.topic_service import TopicService
from services.participant_service import ParticipantService

router = APIRouter(prefix="/api/v1/sprints/{sprint_id}/topics", tags=["topics"])


def get_participant_from_token(token: str, sprint_id: str) -> dict:
    """Helper to extract and validate participant from session token."""
    if not token or not token.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token_value = token.replace("Bearer ", "")
    session = ParticipantService.validate_session_token(token_value)
    
    if not session or session.get("sprint_id") != sprint_id:
        raise HTTPException(status_code=401, detail="Invalid session token")
    
    return session


@router.post("", response_model=TopicResponse, status_code=201)
async def create_topic(
    sprint_id: str,
    topic_data: TopicCreate,
    authorization: Optional[str] = Header(None)
):
    """
    Create a new topic.
    
    Requires valid session token in Authorization header.
    Rate limited to 3 topics per 24 hours per participant.
    """
    session = get_participant_from_token(authorization, sprint_id)
    participant_id = session.get("participant_id")
    
    try:
        # Check rate limit
        if not TopicService.check_rate_limit(participant_id, sprint_id):
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Maximum 3 topics per 24 hours."
            )
        
        # Create topic
        topic_id = TopicService.create_topic({
            "sprint_id": sprint_id,
            "participant_id": participant_id,
            "body": topic_data.body
        })
        
        # Get created topic
        topic = TopicService.get_topic_by_id(topic_id, sprint_id)
        
        if not topic:
            raise HTTPException(status_code=500, detail="Failed to retrieve created topic")
        
        # Get participant pseudonym
        pseudonym = ParticipantService.get_participant_pseudonym(participant_id, sprint_id)
        
        return TopicResponse(
            topic_id=topic["id"],
            participant_id=topic["participant_id"],
            pseudonym=pseudonym or "Unknown",
            body=topic["body"],
            support_count=topic.get("support_count", 0),
            is_archived=topic.get("is_archived", False),
            is_removed=topic.get("is_removed", False),
            created_at=topic["created_at"],
            updated_at=topic["updated_at"],
            last_activity_at=topic["last_activity_at"],
            duplicate_of_topic_id=topic.get("duplicate_of_topic_id"),
            duplicate_flag_explanation=topic.get("duplicate_flag_explanation")
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create topic: {str(e)}")


@router.get("", response_model=TopicListResponse)
async def list_topics(
    sprint_id: str,
    sort_by: str = Query(default="support_count", regex="^(support_count|created_at)$")
):
    """
    List all topics for a sprint.
    
    Can be sorted by support_count (default) or created_at.
    """
    try:
        topics = TopicService.list_topics(sprint_id, sort_by=sort_by)
        
        # Enrich topics with pseudonyms
        enriched_topics = []
        for topic in topics:
            pseudonym = ParticipantService.get_participant_pseudonym(
                topic["participant_id"],
                sprint_id
            )
            
            enriched_topics.append(TopicResponse(
                topic_id=topic["id"],
                participant_id=topic["participant_id"],
                pseudonym=pseudonym or "Unknown",
                body=topic["body"],
                support_count=topic.get("support_count", 0),
                is_archived=topic.get("is_archived", False),
                is_removed=topic.get("is_removed", False),
                created_at=topic["created_at"],
                updated_at=topic["updated_at"],
                last_activity_at=topic["last_activity_at"],
                duplicate_of_topic_id=topic.get("duplicate_of_topic_id"),
                duplicate_flag_explanation=topic.get("duplicate_flag_explanation")
            ))
        
        return TopicListResponse(
            topics=enriched_topics,
            total_count=len(enriched_topics)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list topics: {str(e)}")


@router.get("/search", response_model=TopicSearchResponse)
async def search_topics(
    sprint_id: str,
    q: str = Query(..., min_length=1, max_length=200, description="Search query")
):
    """
    Search topics by keyword.
    
    Case-insensitive search across topic bodies.
    """
    try:
        topics = TopicService.search_topics(sprint_id, q)
        
        # Enrich topics with pseudonyms
        enriched_topics = []
        for topic in topics:
            pseudonym = ParticipantService.get_participant_pseudonym(
                topic["participant_id"],
                sprint_id
            )
            
            enriched_topics.append(TopicResponse(
                topic_id=topic["id"],
                participant_id=topic["participant_id"],
                pseudonym=pseudonym or "Unknown",
                body=topic["body"],
                support_count=topic.get("support_count", 0),
                is_archived=topic.get("is_archived", False),
                is_removed=topic.get("is_removed", False),
                created_at=topic["created_at"],
                updated_at=topic["updated_at"],
                last_activity_at=topic["last_activity_at"],
                duplicate_of_topic_id=topic.get("duplicate_of_topic_id"),
                duplicate_flag_explanation=topic.get("duplicate_flag_explanation")
            ))
        
        return TopicSearchResponse(
            topics=enriched_topics,
            query=q,
            result_count=len(enriched_topics)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search topics: {str(e)}")


@router.post("/check-duplicates", response_model=TopicDuplicateCheckResponse)
async def check_duplicates(
    sprint_id: str,
    body: str = Query(..., min_length=200, max_length=500),
    authorization: Optional[str] = Header(None)
):
    """
    Check for duplicate or similar topics before creating.
    
    Uses Jaccard similarity to find similar topics.
    Requires valid session token.
    """
    session = get_participant_from_token(authorization, sprint_id)
    
    try:
        similar_topics = TopicService.find_similar_topics(sprint_id, body, limit=5)
        
        # Enrich with pseudonyms
        enriched_similar = []
        for topic in similar_topics:
            pseudonym = ParticipantService.get_participant_pseudonym(
                topic["participant_id"],
                sprint_id
            )
            
            enriched_similar.append(TopicSimilarityResponse(
                topic_id=topic["id"],
                body=topic["body"],
                support_count=topic.get("support_count", 0),
                similarity_score=topic.get("similarity_score", 0.0),
                pseudonym=pseudonym or "Unknown"
            ))
        
        return TopicDuplicateCheckResponse(
            similar_topics=enriched_similar,
            has_duplicates=len(enriched_similar) > 0
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check duplicates: {str(e)}")


@router.get("/character-count", response_model=CharacterCountResponse)
async def get_character_count(
    sprint_id: str,
    text: str = Query(..., max_length=600)
):
    """
    Get character count feedback for topic text.
    
    Returns count, label, and whether submission is allowed.
    """
    try:
        count = len(text)
        return CharacterCountResponse.from_count(count)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get character count: {str(e)}")


@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(
    sprint_id: str,
    topic_id: str
):
    """
    Get a specific topic by ID.
    """
    try:
        topic = TopicService.get_topic_by_id(topic_id, sprint_id)
        
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        pseudonym = ParticipantService.get_participant_pseudonym(
            topic["participant_id"],
            sprint_id
        )
        
        return TopicResponse(
            topic_id=topic["id"],
            participant_id=topic["participant_id"],
            pseudonym=pseudonym or "Unknown",
            body=topic["body"],
            support_count=topic.get("support_count", 0),
            is_archived=topic.get("is_archived", False),
            is_removed=topic.get("is_removed", False),
            created_at=topic["created_at"],
            updated_at=topic["updated_at"],
            last_activity_at=topic["last_activity_at"],
            duplicate_of_topic_id=topic.get("duplicate_of_topic_id"),
            duplicate_flag_explanation=topic.get("duplicate_flag_explanation")
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get topic: {str(e)}")
