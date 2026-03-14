from datetime import datetime, timezone
from typing import List, Dict
from google.cloud import firestore


class LifecycleService:
    """Service for managing sprint lifecycle state transitions."""
    
    def __init__(self, db: firestore.Client):
        self.db = db
    
    def get_sprint_state(self, starts_at: datetime, ends_at: datetime) -> str:
        """Determine sprint state based on current time."""
        now = datetime.now(timezone.utc)
        
        if now < starts_at:
            return "scheduled"
        elif now >= starts_at and now < ends_at:
            return "active"
        else:
            return "closed"
    
    def is_sprint_active(self, sprint_data: dict) -> bool:
        """Check if a sprint is currently active."""
        starts_at = sprint_data.get('starts_at')
        ends_at = sprint_data.get('ends_at')
        
        if not starts_at or not ends_at:
            return False
        
        # Handle timezone-naive datetimes (from tests)
        if starts_at.tzinfo is None:
            starts_at = starts_at.replace(tzinfo=timezone.utc)
        if ends_at.tzinfo is None:
            ends_at = ends_at.replace(tzinfo=timezone.utc)
        
        state = self.get_sprint_state(starts_at, ends_at)
        return state == "active"
    
    def check_and_update_sprint_states(self) -> Dict[str, int]:
        """
        Check all sprints and update their states if needed.
        Returns count of sprints transitioned by state.
        
        Note: State is computed from starts_at/ends_at, not stored.
        This method is kept for potential future use (e.g., sending notifications).
        """
        now = datetime.now(timezone.utc)
        transitions = {
            "scheduled_to_active": 0,
            "active_to_closed": 0
        }
        
        sprints_ref = self.db.collection("sprints")
        all_sprints = sprints_ref.stream()
        
        for sprint_doc in all_sprints:
            sprint_data = sprint_doc.to_dict()
            starts_at = sprint_data["starts_at"]
            ends_at = sprint_data["ends_at"]
            
            current_state = self.get_sprint_state(starts_at, ends_at)
            
            if current_state == "active" and now >= starts_at:
                transitions["scheduled_to_active"] += 1
            elif current_state == "closed" and now >= ends_at:
                transitions["active_to_closed"] += 1
        
        return transitions
    
    def get_sprints_by_state(self, state: str) -> List[Dict]:
        """Get all sprints in a specific state (computed from timestamps)."""
        sprints_ref = self.db.collection("sprints")
        all_sprints = sprints_ref.stream()
        
        result = []
        for sprint_doc in all_sprints:
            sprint_data = sprint_doc.to_dict()
            starts_at = sprint_data["starts_at"]
            ends_at = sprint_data["ends_at"]
            
            current_state = self.get_sprint_state(starts_at, ends_at)
            
            if current_state == state:
                sprint_data["id"] = sprint_doc.id
                result.append(sprint_data)
        
        return result
    
    def close_sprint_early(self, sprint_id: str, admin_token_hash: str) -> bool:
        """
        Close a sprint early (before end date).
        Returns True if successful, False if sprint not found or already closed.
        """
        sprint_ref = self.db.collection("sprints").document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            return False
        
        sprint_data = sprint_doc.to_dict()
        starts_at = sprint_data["starts_at"]
        ends_at = sprint_data["ends_at"]
        
        current_state = self.get_sprint_state(starts_at, ends_at)
        
        if current_state == "closed":
            return False
        
        now = datetime.now(timezone.utc)
        sprint_ref.update({
            "ends_at": now,
            "closed_early": True,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        
        return True
