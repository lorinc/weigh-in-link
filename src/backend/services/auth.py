"""
Authentication service for admin tokens and session tokens.

Handles:
- Admin token generation and validation (bcrypt)
- Session token generation and validation (JWT)
"""

import secrets
import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import os


SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"


class AuthService:
    """Service for authentication operations."""

    @staticmethod
    def generate_admin_token() -> tuple[str, str]:
        """
        Generate a cryptographically secure admin token.
        
        Returns:
            tuple: (plain_token, hashed_token)
                - plain_token: 256-bit random token (hex encoded)
                - hashed_token: bcrypt hash of the token
        """
        # Generate 256-bit (32 bytes) random token
        token = secrets.token_hex(32)
        
        # Hash the token with bcrypt
        token_hash = bcrypt.hashpw(token.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        return token, token_hash

    @staticmethod
    def validate_admin_token(token: str, token_hash: str) -> bool:
        """
        Validate an admin token against its hash.
        
        Args:
            token: Plain text token
            token_hash: Bcrypt hash to validate against
            
        Returns:
            bool: True if token is valid, False otherwise
        """
        try:
            return bcrypt.checkpw(token.encode('utf-8'), token_hash.encode('utf-8'))
        except Exception:
            return False

    @staticmethod
    def generate_session_token(
        participant_id: str,
        sprint_id: str,
        expires_in_seconds: int = 86400  # 24 hours default
    ) -> str:
        """
        Generate a JWT session token for a participant.
        
        Args:
            participant_id: Unique participant identifier
            sprint_id: Sprint identifier
            expires_in_seconds: Token expiration time (default 24 hours)
            
        Returns:
            str: JWT token
        """
        # Calculate expiration time
        if expires_in_seconds < 0:
            # For testing expired tokens
            exp = datetime.utcnow() + timedelta(seconds=expires_in_seconds)
        else:
            exp = datetime.utcnow() + timedelta(seconds=expires_in_seconds)
        
        payload = {
            'participant_id': participant_id,
            'sprint_id': sprint_id,
            'exp': exp,
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
        return token

    @staticmethod
    def validate_session_token(token: str) -> Dict[str, Any]:
        """
        Validate a session token and extract payload.
        
        Args:
            token: JWT token to validate
            
        Returns:
            dict: {
                'valid': bool,
                'participant_id': str (if valid),
                'sprint_id': str (if valid),
                'error': str (if invalid)
            }
        """
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return {
                'valid': True,
                'participant_id': payload.get('participant_id'),
                'sprint_id': payload.get('sprint_id')
            }
        except jwt.ExpiredSignatureError:
            return {
                'valid': False,
                'error': 'Token has expired'
            }
        except jwt.InvalidTokenError:
            return {
                'valid': False,
                'error': 'Invalid token'
            }
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }
