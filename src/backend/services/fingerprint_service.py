"""
Browser fingerprinting service

Handles browser fingerprint generation, validation, and duplicate detection.
"""

import hashlib
import json
from typing import Dict, Optional, Any
from datetime import datetime
from google.cloud import firestore


class FingerprintService:
    """Service for browser fingerprinting and duplicate detection"""
    
    @staticmethod
    def generate_hash(fingerprint_data: Dict[str, Any]) -> str:
        """
        Generate a consistent hash from fingerprint data
        
        Args:
            fingerprint_data: Dictionary containing fingerprint attributes
            
        Returns:
            str: SHA-256 hash of the fingerprint data
        """
        # Sort keys to ensure consistent hashing
        sorted_data = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.sha256(sorted_data.encode()).hexdigest()
    
    @staticmethod
    def validate(fingerprint_data: Optional[Dict[str, Any]]) -> bool:
        """
        Validate fingerprint data has required fields
        
        Args:
            fingerprint_data: Dictionary containing fingerprint attributes
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not fingerprint_data or not isinstance(fingerprint_data, dict):
            return False
        
        required_fields = [
            "user_agent",
            "screen_resolution",
            "timezone",
            "canvas_hash",
            "webgl_hash"
        ]
        
        return all(field in fingerprint_data for field in required_fields)
    
    @staticmethod
    def store_fingerprint(
        sprint_id: str,
        fingerprint_data: Dict[str, Any],
        participant_id: Optional[str] = None
    ) -> str:
        """
        Store fingerprint data in Firestore
        
        Args:
            sprint_id: The sprint ID
            fingerprint_data: The fingerprint data to store
            participant_id: Optional participant ID if known
            
        Returns:
            str: The fingerprint log ID
        """
        db = firestore.Client()
        fingerprint_hash = FingerprintService.generate_hash(fingerprint_data)
        
        log_data = {
            "fingerprint_hash": fingerprint_hash,
            "fingerprint_details": fingerprint_data,
            "participant_id": participant_id,
            "attempt_count": 1,
            "created_at": firestore.SERVER_TIMESTAMP
        }
        
        # Store in fingerprint_logs subcollection
        doc_ref = db.collection("sprints").document(sprint_id).collection("fingerprint_logs").document()
        doc_ref.set(log_data)
        
        return doc_ref.id
    
    @staticmethod
    def find_existing_participant(sprint_id: str, fingerprint_hash: str) -> Optional[str]:
        """
        Find existing participant with matching fingerprint
        
        Args:
            sprint_id: The sprint ID
            fingerprint_hash: The fingerprint hash to search for
            
        Returns:
            Optional[str]: Participant ID if found, None otherwise
        """
        db = firestore.Client()
        
        # Query fingerprint logs for this hash
        logs_ref = db.collection("sprints").document(sprint_id).collection("fingerprint_logs")
        query = logs_ref.where("fingerprint_hash", "==", fingerprint_hash).limit(1)
        
        docs = query.stream()
        for doc in docs:
            data = doc.to_dict()
            if data.get("participant_id"):
                return data["participant_id"]
        
        return None
    
    @staticmethod
    def is_duplicate_attempt(sprint_id: str, fingerprint_hash: str) -> bool:
        """
        Check if this fingerprint has already been used in this sprint
        
        Args:
            sprint_id: The sprint ID
            fingerprint_hash: The fingerprint hash to check
            
        Returns:
            bool: True if duplicate, False otherwise
        """
        participant_id = FingerprintService.find_existing_participant(sprint_id, fingerprint_hash)
        return participant_id is not None
    
    @staticmethod
    def log_duplicate_attempt(sprint_id: str, fingerprint_hash: str) -> None:
        """
        Log a duplicate fingerprint attempt
        
        Args:
            sprint_id: The sprint ID
            fingerprint_hash: The fingerprint hash
        """
        db = firestore.Client()
        
        # Find existing log and increment attempt count
        logs_ref = db.collection("sprints").document(sprint_id).collection("fingerprint_logs")
        query = logs_ref.where("fingerprint_hash", "==", fingerprint_hash).limit(1)
        
        docs = list(query.stream())
        if docs:
            doc = docs[0]
            doc.reference.update({
                "attempt_count": firestore.Increment(1),
                "last_attempt_at": firestore.SERVER_TIMESTAMP
            })
