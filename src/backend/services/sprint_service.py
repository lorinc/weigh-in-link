"""
Sprint service for CRUD operations.

Handles:
- Sprint creation
- Sprint retrieval
- Sprint updates
- Sprint archival
"""

from datetime import datetime
from typing import Optional
from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter

from models.sprint import SprintCreate, SprintUpdate, SprintResponse, SprintCreateResponse
from services.auth import AuthService


class SprintService:
    """Service for sprint operations."""

    def __init__(self, db: firestore.Client):
        self.db = db
        self.auth_service = AuthService()

    def create_sprint(self, sprint_data: SprintCreate, base_url: str = "https://weighin.link") -> SprintCreateResponse:
        """
        Create a new sprint.
        
        Args:
            sprint_data: Sprint creation data
            base_url: Base URL for generating links
            
        Returns:
            SprintCreateResponse with sprint ID, admin token, and URLs
        """
        # Generate admin token
        admin_token, admin_token_hash = self.auth_service.generate_admin_token()
        
        # Create sprint document
        sprint_ref = self.db.collection('sprints').document()
        sprint_id = sprint_ref.id
        
        now = firestore.SERVER_TIMESTAMP
        
        sprint_doc = {
            'title': sprint_data.title,
            'welcome_message': sprint_data.welcome_message,
            'starts_at': sprint_data.starts_at,
            'ends_at': sprint_data.ends_at,
            'support_budget': sprint_data.support_budget,
            'email_verification_required': sprint_data.email_verification_required,
            'admin_token_hash': admin_token_hash,
            'is_archived': False,
            'created_at': now,
            'updated_at': now
        }
        
        sprint_ref.set(sprint_doc)
        
        # Generate URLs
        public_url = f"{base_url}/sprint/{sprint_id}"
        admin_url = f"{base_url}/sprint/{sprint_id}/admin/{admin_token}"
        
        return SprintCreateResponse(
            sprint_id=sprint_id,
            admin_token=admin_token,
            public_url=public_url,
            admin_url=admin_url
        )

    def get_sprint(self, sprint_id: str) -> Optional[SprintResponse]:
        """
        Retrieve a sprint by ID (public view - no admin token hash).
        
        Args:
            sprint_id: Sprint identifier
            
        Returns:
            SprintResponse or None if not found
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            return None
        
        data = sprint_doc.to_dict()
        
        return SprintResponse(
            sprint_id=sprint_id,
            title=data['title'],
            welcome_message=data['welcome_message'],
            starts_at=data['starts_at'],
            ends_at=data['ends_at'],
            support_budget=data['support_budget'],
            email_verification_required=data['email_verification_required'],
            is_archived=data['is_archived'],
            created_at=data['created_at'],
            updated_at=data['updated_at']
        )

    def update_sprint(self, sprint_id: str, update_data: SprintUpdate) -> Optional[SprintResponse]:
        """
        Update a sprint (requires admin token).
        
        Args:
            sprint_id: Sprint identifier
            update_data: Update data including admin token
            
        Returns:
            Updated SprintResponse or None if not found/unauthorized
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            return None
        
        data = sprint_doc.to_dict()
        
        # Validate admin token
        if not self.auth_service.validate_admin_token(update_data.admin_token, data['admin_token_hash']):
            raise PermissionError("Invalid admin token")
        
        # Build update dict (only include provided fields)
        update_dict = {}
        if update_data.title is not None:
            update_dict['title'] = update_data.title
        if update_data.welcome_message is not None:
            update_dict['welcome_message'] = update_data.welcome_message
        if update_data.starts_at is not None:
            update_dict['starts_at'] = update_data.starts_at
        if update_data.ends_at is not None:
            update_dict['ends_at'] = update_data.ends_at
        if update_data.support_budget is not None:
            update_dict['support_budget'] = update_data.support_budget
        if update_data.email_verification_required is not None:
            update_dict['email_verification_required'] = update_data.email_verification_required
        
        update_dict['updated_at'] = firestore.SERVER_TIMESTAMP
        
        sprint_ref.update(update_dict)
        
        # Return updated sprint
        return self.get_sprint(sprint_id)

    def archive_sprint(self, sprint_id: str, admin_token: str) -> Optional[SprintResponse]:
        """
        Archive a sprint (requires admin token).
        
        Args:
            sprint_id: Sprint identifier
            admin_token: Admin token for authorization
            
        Returns:
            Updated SprintResponse or None if not found/unauthorized
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            return None
        
        data = sprint_doc.to_dict()
        
        # Validate admin token
        if not self.auth_service.validate_admin_token(admin_token, data['admin_token_hash']):
            raise PermissionError("Invalid admin token")
        
        sprint_ref.update({
            'is_archived': True,
            'updated_at': firestore.SERVER_TIMESTAMP
        })
        
        return self.get_sprint(sprint_id)
