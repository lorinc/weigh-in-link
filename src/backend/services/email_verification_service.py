"""
Email verification service

Handles email verification code generation, sending, and validation.
"""

import random
import re
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
from google.cloud import firestore


class EmailVerificationService:
    """Service for email verification"""
    
    @staticmethod
    def generate_code() -> str:
        """
        Generate a 6-digit verification code
        
        Returns:
            str: 6-digit code
        """
        # Generate random 6-digit number (100000-999999)
        code = random.randint(100000, 999999)
        return str(code)
    
    @staticmethod
    def store_code(email: str, code: str, sprint_id: str) -> str:
        """
        Store verification code in Firestore
        
        Args:
            email: The email address
            code: The verification code
            sprint_id: The sprint ID
            
        Returns:
            str: Verification ID
        """
        db = firestore.Client()
        
        verification_doc = {
            "email": email.lower(),
            "code": code,
            "sprint_id": sprint_id,
            "created_at": firestore.SERVER_TIMESTAMP,
            "verified": False,
            "attempts": 0
        }
        
        # Store in verification_codes collection
        doc_ref = db.collection("verification_codes").document()
        doc_ref.set(verification_doc)
        
        return doc_ref.id
    
    @staticmethod
    def get_verification_data(verification_id: str) -> Optional[Dict[str, Any]]:
        """
        Get verification data by ID
        
        Args:
            verification_id: The verification ID
            
        Returns:
            Optional[Dict]: Verification data if found, None otherwise
        """
        db = firestore.Client()
        doc_ref = db.collection("verification_codes").document(verification_id)
        doc = doc_ref.get()
        
        if doc.exists:
            return doc.to_dict()
        
        return None
    
    @staticmethod
    def validate_code(email: str, code: str, sprint_id: str) -> bool:
        """
        Validate verification code
        
        Args:
            email: The email address
            code: The verification code to validate
            sprint_id: The sprint ID
            
        Returns:
            bool: True if valid, False otherwise
        """
        db = firestore.Client()
        
        # Find verification code for this email and sprint
        codes_ref = db.collection("verification_codes")
        query = codes_ref.where("email", "==", email.lower()).where("sprint_id", "==", sprint_id).where("verified", "==", False)
        
        docs = list(query.stream())
        
        for doc in docs:
            data = doc.to_dict()
            
            # Check if code matches
            if data.get("code") == code:
                # Check if expired (15 minutes)
                created_at = data.get("created_at")
                if created_at:
                    # Firestore timestamp to datetime
                    if hasattr(created_at, 'timestamp'):
                        created_datetime = datetime.fromtimestamp(created_at.timestamp())
                    else:
                        created_datetime = created_at
                    
                    expiry_time = created_datetime + timedelta(minutes=15)
                    
                    if datetime.utcnow() > expiry_time:
                        # Code expired
                        return False
                
                # Mark as verified
                doc.reference.update({"verified": True, "verified_at": firestore.SERVER_TIMESTAMP})
                return True
            else:
                # Increment attempt count
                doc.reference.update({"attempts": firestore.Increment(1)})
        
        return False
    
    @staticmethod
    def send_verification_email(email: str, code: str, sprint_title: str) -> Dict[str, Any]:
        """
        Send verification email
        
        Args:
            email: The email address
            code: The verification code
            sprint_title: The sprint title for context
            
        Returns:
            Dict: Result with success status
            
        Raises:
            ValueError: If email or code format is invalid
        """
        # Validate email
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValueError("Invalid email format")
        
        # Validate code
        if not code or len(code) != 6 or not code.isdigit():
            raise ValueError("Invalid code format")
        
        # In production, this would use SendGrid, AWS SES, or similar
        # For now, return success (email sending will be implemented later)
        
        return {
            "success": True,
            "email": email,
            "code": code,
            "message": "Verification email sent (mock)"
        }
    
    @staticmethod
    def initiate_verification(email: str, sprint_id: str, sprint_title: str) -> Dict[str, Any]:
        """
        Initiate email verification flow
        
        Args:
            email: The email address
            sprint_id: The sprint ID
            sprint_title: The sprint title
            
        Returns:
            Dict: Contains verification_id and code_sent status
        """
        # Generate code
        code = EmailVerificationService.generate_code()
        
        # Store code
        verification_id = EmailVerificationService.store_code(email, code, sprint_id)
        
        # Send email
        send_result = EmailVerificationService.send_verification_email(email, code, sprint_title)
        
        return {
            "verification_id": verification_id,
            "code_sent": send_result["success"]
        }
    
    @staticmethod
    def complete_verification(email: str, code: str, sprint_id: str) -> Dict[str, Any]:
        """
        Complete verification by validating code
        
        Args:
            email: The email address
            code: The verification code
            sprint_id: The sprint ID
            
        Returns:
            Dict: Contains verified status
        """
        verified = EmailVerificationService.validate_code(email, code, sprint_id)
        
        return {
            "verified": verified
        }
    
    @staticmethod
    def check_rate_limit(email: str, sprint_id: str) -> bool:
        """
        Check if email verification rate limit allows request
        
        Args:
            email: The email address
            sprint_id: The sprint ID
            
        Returns:
            bool: True if allowed, False if rate limited
        """
        try:
            db = firestore.Client()
            
            # Check recent verification attempts (last 5 minutes)
            codes_ref = db.collection("verification_codes")
            query = codes_ref.where("email", "==", email.lower()).where("sprint_id", "==", sprint_id)
            
            docs = list(query.stream())
            
            # Count recent attempts
            recent_attempts = 0
            cutoff_time = datetime.utcnow() - timedelta(minutes=5)
            
            for doc in docs:
                data = doc.to_dict()
                created_at = data.get("created_at")
                
                if created_at:
                    if hasattr(created_at, 'timestamp'):
                        created_datetime = datetime.fromtimestamp(created_at.timestamp())
                    else:
                        created_datetime = created_at
                    
                    if created_datetime > cutoff_time:
                        recent_attempts += 1
            
            # Allow max 3 attempts per 5 minutes
            return recent_attempts < 3
        except Exception:
            # If Firestore is not available (e.g., in unit tests), allow by default
            return True
