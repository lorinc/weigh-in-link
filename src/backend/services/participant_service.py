"""
Participant service

Handles participant identification, session management, and data retrieval.
"""

import re
import secrets
import jwt
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
from google.cloud import firestore
from services.pseudonym_service import PseudonymService
from services.fingerprint_service import FingerprintService


class ParticipantService:
    """Service for participant management"""
    
    # JWT secret for session tokens (should be in environment variable in production)
    _JWT_SECRET = secrets.token_urlsafe(32)
    
    @staticmethod
    def create_participant(participant_data: Dict[str, Any]) -> str:
        """
        Create a new participant
        
        Args:
            participant_data: Dictionary with sprint_id, name, email, fingerprint_hash, pseudonym
            
        Returns:
            str: The participant ID
            
        Raises:
            ValueError: If validation fails
        """
        # Validate name
        name = participant_data.get("name", "").strip()
        if not name:
            raise ValueError("Name is required")
        if len(name) > 50:
            raise ValueError("Name must be 1-50 characters")
        
        # Validate email if provided
        email = participant_data.get("email")
        if email:
            if not ParticipantService.validate_email(email, required=True):
                raise ValueError("Invalid email format")
        
        db = firestore.Client()
        sprint_id = participant_data["sprint_id"]
        
        # Create participant document
        participant_doc = {
            "name": name,
            "email": email,
            "email_verified": False,
            "pseudonym": participant_data["pseudonym"],
            "fingerprint_hash": participant_data["fingerprint_hash"],
            "created_at": firestore.SERVER_TIMESTAMP,
            "last_seen_at": firestore.SERVER_TIMESTAMP,
            "is_revealed": False
        }
        
        # Store in participants subcollection
        doc_ref = db.collection("sprints").document(sprint_id).collection("participants").document()
        doc_ref.set(participant_doc)
        
        return doc_ref.id
    
    @staticmethod
    def generate_session_token(participant_id: str, sprint_id: str) -> str:
        """
        Generate a JWT session token
        
        Args:
            participant_id: The participant ID
            sprint_id: The sprint ID
            
        Returns:
            str: JWT session token
        """
        payload = {
            "participant_id": participant_id,
            "sprint_id": sprint_id,
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(days=30)
        }
        
        return jwt.encode(payload, ParticipantService._JWT_SECRET, algorithm="HS256")
    
    @staticmethod
    def validate_session_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Validate and decode a session token
        
        Args:
            token: The JWT token to validate
            
        Returns:
            Optional[Dict]: Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(token, ParticipantService._JWT_SECRET, algorithms=["HS256"])
            return payload
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None
    
    @staticmethod
    def get_participant_by_id(participant_id: str, sprint_id: str) -> Optional[Dict[str, Any]]:
        """
        Get participant data by ID
        
        Args:
            participant_id: The participant ID
            sprint_id: The sprint ID
            
        Returns:
            Optional[Dict]: Participant data if found, None otherwise
        """
        db = firestore.Client()
        doc_ref = db.collection("sprints").document(sprint_id).collection("participants").document(participant_id)
        doc = doc_ref.get()
        
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        
        return None
    
    @staticmethod
    def get_participant_by_fingerprint(sprint_id: str, fingerprint_hash: str) -> Optional[Dict[str, Any]]:
        """
        Get participant data by fingerprint hash
        
        Args:
            sprint_id: The sprint ID
            fingerprint_hash: The fingerprint hash
            
        Returns:
            Optional[Dict]: Participant data if found, None otherwise
        """
        db = firestore.Client()
        participants_ref = db.collection("sprints").document(sprint_id).collection("participants")
        query = participants_ref.where("fingerprint_hash", "==", fingerprint_hash).limit(1)
        
        docs = list(query.stream())
        if docs:
            doc = docs[0]
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        
        return None
    
    @staticmethod
    def get_participant_pseudonym(participant_id: str, sprint_id: str) -> Optional[str]:
        """
        Get participant's pseudonym
        
        Args:
            participant_id: The participant ID
            sprint_id: The sprint ID
            
        Returns:
            Optional[str]: Pseudonym if found, None otherwise
        """
        participant = ParticipantService.get_participant_by_id(participant_id, sprint_id)
        return participant.get("pseudonym") if participant else None
    
    @staticmethod
    def identify_participant(identification_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Complete participant identification flow
        
        Args:
            identification_data: Dict with sprint_id, name, email, fingerprint_data
            
        Returns:
            Dict: Contains participant_id, pseudonym, session_token, is_new
        """
        sprint_id = identification_data["sprint_id"]
        name = identification_data["name"]
        email = identification_data.get("email")
        fingerprint_data = identification_data["fingerprint_data"]
        
        # Generate fingerprint hash
        fingerprint_hash = FingerprintService.generate_hash(fingerprint_data)
        
        # Check if participant already exists with this fingerprint
        existing_participant = ParticipantService.get_participant_by_fingerprint(sprint_id, fingerprint_hash)
        
        if existing_participant:
            # Returning participant
            participant_id = existing_participant["id"]
            pseudonym = existing_participant["pseudonym"]
            is_new = False
        else:
            # New participant - get existing pseudonyms to ensure uniqueness
            db = firestore.Client()
            participants_ref = db.collection("sprints").document(sprint_id).collection("participants")
            existing_pseudonyms = [doc.to_dict().get("pseudonym") for doc in participants_ref.stream()]
            
            # Generate unique pseudonym
            pseudonym = PseudonymService.generate_unique(existing_pseudonyms)
            
            # Create participant
            participant_id = ParticipantService.create_participant({
                "sprint_id": sprint_id,
                "name": name,
                "email": email,
                "fingerprint_hash": fingerprint_hash,
                "pseudonym": pseudonym
            })
            
            # Store fingerprint
            FingerprintService.store_fingerprint(sprint_id, fingerprint_data, participant_id)
            
            is_new = True
        
        # Generate session token
        session_token = ParticipantService.generate_session_token(participant_id, sprint_id)
        
        return {
            "participant_id": participant_id,
            "pseudonym": pseudonym,
            "session_token": session_token,
            "is_new": is_new
        }
    
    @staticmethod
    def validate_name(name: Optional[str]) -> bool:
        """
        Validate participant name
        
        Args:
            name: The name to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not name or not isinstance(name, str):
            return False
        
        name = name.strip()
        if not name:
            return False
        
        if len(name) > 50:
            return False
        
        return True
    
    @staticmethod
    def validate_email(email: Optional[str], required: bool = False) -> bool:
        """
        Validate email format
        
        Args:
            email: The email to validate
            required: Whether email is required
            
        Returns:
            bool: True if valid, False otherwise
        """
        if email is None:
            return not required
        
        if not isinstance(email, str):
            return False
        
        # Basic email regex
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(email_pattern, email) is not None
    
    @staticmethod
    def restore_session_by_fingerprint(sprint_id: str, fingerprint_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Restore participant session using only fingerprint data
        
        This method allows automatic session restoration when a user revisits
        without cookies. If the fingerprint matches an existing participant,
        their session is silently restored.
        
        Args:
            sprint_id: The sprint ID
            fingerprint_data: Browser fingerprint data
            
        Returns:
            Optional[Dict]: Contains participant_id, pseudonym, session_token if found, None otherwise
        """
        # Generate fingerprint hash
        fingerprint_hash = FingerprintService.generate_hash(fingerprint_data)
        
        # Check if participant exists with this fingerprint
        existing_participant = ParticipantService.get_participant_by_fingerprint(sprint_id, fingerprint_hash)
        
        if existing_participant:
            # Participant found - restore session
            participant_id = existing_participant["id"]
            pseudonym = existing_participant["pseudonym"]
            
            # Generate new session token
            session_token = ParticipantService.generate_session_token(participant_id, sprint_id)
            
            # Update last_seen_at
            db = firestore.Client()
            participant_ref = db.collection("sprints").document(sprint_id).collection("participants").document(participant_id)
            participant_ref.update({"last_seen_at": firestore.SERVER_TIMESTAMP})
            
            return {
                "participant_id": participant_id,
                "pseudonym": pseudonym,
                "session_token": session_token
            }
        
        return None
