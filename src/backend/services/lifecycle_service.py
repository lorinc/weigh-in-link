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
    
    def check_and_update_sprint_states(self) -> Dict[str, int]:
        """
        Check all sprints and update their states if needed.
        Returns count of sprints transitioned by state.
        """
        now = datetime.now(timezone.utc)
        transitions = {
            "scheduled_to_active": 0,
            "active_to_closed": 0
        }
        
        sprints_ref = self.db.collection("sprints")
        
        scheduled_sprints = sprints_ref.where("state", "==", "scheduled").stream()
        for sprint_doc in scheduled_sprints:
            sprint_data = sprint_doc.to_dict()
            starts_at = sprint_data["starts_at"]
            
            if now >= starts_at:
                sprint_doc.reference.update({
                    "state": "active",
                    "updated_at": firestore.SERVER_TIMESTAMP
                })
                transitions["scheduled_to_active"] += 1
        
        active_sprints = sprints_ref.where("state", "==", "active").stream()
        for sprint_doc in active_sprints:
            sprint_data = sprint_doc.to_dict()
            ends_at = sprint_data["ends_at"]
            
            if now >= ends_at:
                sprint_doc.reference.update({
                    "state": "closed",
                    "updated_at": firestore.SERVER_TIMESTAMP
                })
                transitions["active_to_closed"] += 1
        
        return transitions
    
    def get_sprints_by_state(self, state: str) -> List[Dict]:
        """Get all sprints in a specific state."""
        sprints_ref = self.db.collection("sprints")
        sprints = sprints_ref.where("state", "==", state).stream()
        
        result = []
        for sprint_doc in sprints:
            sprint_data = sprint_doc.to_dict()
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
        
        if sprint_data.get("state") == "closed":
            return False
        
        sprint_ref.update({
            "state": "closed",
            "closed_early": True,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        
        return True
