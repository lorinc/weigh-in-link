"""
Participant API routes

Handles participant identification, session management, and verification.
"""

from fastapi import APIRouter, HTTPException, Header
from typing import Optional

from models.participant import (
    ParticipantIdentify,
    ParticipantResponse,
    ParticipantSession,
    FingerprintRestore,
    FingerprintRestoreResponse
)
from services.participant_service import ParticipantService
from services.email_verification_service import EmailVerificationService

router = APIRouter(prefix="/api/v1/sprints/{sprint_id}", tags=["participants"])


@router.post("/identify", response_model=ParticipantResponse, status_code=200)
async def identify_participant(
    sprint_id: str,
    identification_data: ParticipantIdentify
):
    """
    Identify a participant in a sprint.
    
    This endpoint handles the complete participant identification flow:
    - Checks for existing participant via fingerprint
    - Generates unique pseudonym for new participants
    - Creates participant record
    - Returns session token
    """
    try:
        result = ParticipantService.identify_participant({
            "sprint_id": sprint_id,
            "name": identification_data.name,
            "email": identification_data.email,
            "fingerprint_data": identification_data.fingerprint_data
        })
        
        # Get participant details to check email verification status
        participant = ParticipantService.get_participant_by_id(
            result["participant_id"],
            sprint_id
        )
        
        return ParticipantResponse(
            participant_id=result["participant_id"],
            pseudonym=result["pseudonym"],
            session_token=result["session_token"],
            is_new=result["is_new"],
            email_verified=participant.get("email_verified", False) if participant else False
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to identify participant: {str(e)}")


@router.post("/verify-email/send", status_code=200)
async def send_verification_code(
    sprint_id: str,
    email: str,
    authorization: Optional[str] = Header(None)
):
    """
    Send email verification code to participant.
    
    Requires valid session token in Authorization header.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    session = ParticipantService.validate_session_token(token)
    
    if not session or session.get("sprint_id") != sprint_id:
        raise HTTPException(status_code=401, detail="Invalid session token")
    
    try:
        # Check rate limit first
        if not EmailVerificationService.check_rate_limit(email, sprint_id):
            raise HTTPException(
                status_code=429,
                detail="Too many verification attempts. Please try again in 5 minutes."
            )
        
        # Get sprint title for email context
        from google.cloud import firestore
        db = firestore.Client()
        sprint_ref = db.collection("sprints").document(sprint_id)
        sprint_doc = sprint_ref.get()
        sprint_title = sprint_doc.to_dict().get("title", "Weigh-In Sprint") if sprint_doc.exists else "Weigh-In Sprint"
        
        # Initiate verification
        result = EmailVerificationService.initiate_verification(email, sprint_id, sprint_title)
        
        return {
            "message": "Verification code sent",
            "email": email,
            "verification_id": result["verification_id"]
        }
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send verification code: {str(e)}")


@router.post("/verify-email/verify", status_code=200)
async def verify_email_code(
    sprint_id: str,
    email: str,
    code: str,
    authorization: Optional[str] = Header(None)
):
    """
    Verify email with code.
    
    Requires valid session token in Authorization header.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    session = ParticipantService.validate_session_token(token)
    
    if not session or session.get("sprint_id") != sprint_id:
        raise HTTPException(status_code=401, detail="Invalid session token")
    
    try:
        # Validate code
        is_valid = EmailVerificationService.validate_code(email, code, sprint_id)
        
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid or expired verification code")
        
        # Update participant email_verified status
        from google.cloud import firestore
        db = firestore.Client()
        participant_id = session.get("participant_id")
        
        participant_ref = db.collection("sprints").document(sprint_id).collection("participants").document(participant_id)
        participant_ref.update({"email_verified": True})
        
        return {
            "message": "Email verified successfully",
            "email": email
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to verify email: {str(e)}")


@router.post("/restore-session", response_model=FingerprintRestoreResponse, status_code=200)
async def restore_session_by_fingerprint(
    sprint_id: str,
    fingerprint_data: FingerprintRestore
):
    """
    Restore participant session using browser fingerprint only.
    
    This endpoint allows automatic session restoration when a user revisits
    without cookies. If the fingerprint matches an existing participant,
    their session is silently restored without requiring name/email input.
    
    This should be called on page load before prompting for identification.
    """
    try:
        result = ParticipantService.restore_session_by_fingerprint(
            sprint_id,
            fingerprint_data.fingerprint_data
        )
        
        if result:
            return FingerprintRestoreResponse(
                found=True,
                participant_id=result["participant_id"],
                pseudonym=result["pseudonym"],
                session_token=result["session_token"]
            )
        else:
            return FingerprintRestoreResponse(found=False)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to restore session: {str(e)}")


@router.get("/session/validate", response_model=ParticipantSession)
async def validate_session(
    sprint_id: str,
    authorization: Optional[str] = Header(None)
):
    """
    Validate session token and return participant info.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    session = ParticipantService.validate_session_token(token)
    
    if not session or session.get("sprint_id") != sprint_id:
        raise HTTPException(status_code=401, detail="Invalid session token")
    
    # Get participant pseudonym
    participant_id = session.get("participant_id")
    pseudonym = ParticipantService.get_participant_pseudonym(participant_id, sprint_id)
    
    return ParticipantSession(
        participant_id=participant_id,
        sprint_id=sprint_id,
        pseudonym=pseudonym
    )
