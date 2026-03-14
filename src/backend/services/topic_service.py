"""
Topic service

Handles topic creation, validation, search, and duplicate detection.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from google.cloud import firestore


class TopicService:
    """Service for topic management"""
    
    @staticmethod
    def create_topic(topic_data: Dict[str, Any]) -> str:
        """
        Create a new topic
        
        Args:
            topic_data: Dictionary with sprint_id, participant_id, body
            
        Returns:
            str: The topic ID
            
        Raises:
            ValueError: If validation fails
        """
        sprint_id = topic_data["sprint_id"]
        participant_id = topic_data["participant_id"]
        body = topic_data["body"].strip()
        
        # Validate body
        if not body:
            raise ValueError("Topic cannot be empty")
        
        if len(body) < 200 or len(body) > 500:
            raise ValueError("Topic must be 200-500 characters")
        
        db = firestore.Client()
        
        # Create topic document
        topic_doc = {
            "participant_id": participant_id,
            "body": body,
            "support_count": 0,
            "is_archived": False,
            "is_removed": False,
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
            "last_activity_at": firestore.SERVER_TIMESTAMP
        }
        
        # Store in topics subcollection
        doc_ref = db.collection("sprints").document(sprint_id).collection("topics").document()
        doc_ref.set(topic_doc)
        
        return doc_ref.id
    
    @staticmethod
    def get_character_label(char_count: int) -> str:
        """
        Get character counter label based on count
        
        Args:
            char_count: Number of characters
            
        Returns:
            str: Label for the character count
        """
        if char_count < 200:
            return "Write more please"
        elif char_count < 300:
            return "Short, but okay"
        elif char_count <= 400:
            return "Perfect"
        elif char_count <= 475:
            return "Bit wordy"
        elif char_count <= 500:
            return "Too much"
        else:
            return "Cannot write more"
    
    @staticmethod
    def validate_topic_body(body: Optional[str]) -> bool:
        """
        Validate topic body
        
        Args:
            body: The topic body to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not body or not isinstance(body, str):
            return False
        
        body = body.strip()
        if not body:
            return False
        
        if len(body) < 200 or len(body) > 500:
            return False
        
        return True
    
    @staticmethod
    def get_topic_by_id(topic_id: str, sprint_id: str) -> Optional[Dict[str, Any]]:
        """
        Get topic by ID
        
        Args:
            topic_id: The topic ID
            sprint_id: The sprint ID
            
        Returns:
            Optional[Dict]: Topic data if found, None otherwise
        """
        db = firestore.Client()
        doc_ref = db.collection("sprints").document(sprint_id).collection("topics").document(topic_id)
        doc = doc_ref.get()
        
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        
        return None
    
    @staticmethod
    def list_topics(sprint_id: str, sort_by: str = "support_count") -> List[Dict[str, Any]]:
        """
        List all topics for a sprint
        
        Args:
            sprint_id: The sprint ID
            sort_by: Field to sort by (default: support_count)
            
        Returns:
            List[Dict]: List of topics
        """
        db = firestore.Client()
        topics_ref = db.collection("sprints").document(sprint_id).collection("topics")
        
        # Query topics
        if sort_by == "support_count":
            query = topics_ref.order_by("support_count", direction=firestore.Query.DESCENDING)
        else:
            query = topics_ref.order_by("created_at", direction=firestore.Query.DESCENDING)
        
        topics = []
        for doc in query.stream():
            data = doc.to_dict()
            data["id"] = doc.id
            topics.append(data)
        
        return topics
    
    @staticmethod
    def search_topics(sprint_id: str, query: str) -> List[Dict[str, Any]]:
        """
        Search topics by keyword
        
        Args:
            sprint_id: The sprint ID
            query: Search query string
            
        Returns:
            List[Dict]: List of matching topics
        """
        # Get all topics
        all_topics = TopicService.list_topics(sprint_id)
        
        if not query:
            return all_topics
        
        # Simple case-insensitive search
        query_lower = query.lower()
        matching_topics = [
            topic for topic in all_topics
            if query_lower in topic.get("body", "").lower()
        ]
        
        return matching_topics
    
    @staticmethod
    def find_similar_topics(sprint_id: str, topic_body: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Find similar topics using keyword matching
        
        Args:
            sprint_id: The sprint ID
            topic_body: The topic body to compare
            limit: Maximum number of results
            
        Returns:
            List[Dict]: List of similar topics with similarity scores
        """
        # Get all topics
        all_topics = TopicService.list_topics(sprint_id)
        
        # Simple keyword-based similarity
        # In production, this would use embeddings or more sophisticated NLP
        topic_words = set(topic_body.lower().split())
        
        similar_topics = []
        for topic in all_topics:
            topic_words_existing = set(topic.get("body", "").lower().split())
            
            # Calculate Jaccard similarity
            intersection = topic_words & topic_words_existing
            union = topic_words | topic_words_existing
            
            if union:
                similarity = len(intersection) / len(union)
                
                if similarity > 0.1:  # Threshold for similarity
                    topic["similarity_score"] = similarity
                    similar_topics.append(topic)
        
        # Sort by similarity score
        similar_topics.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)
        
        return similar_topics[:limit]
    
    @staticmethod
    def check_rate_limit(participant_id: str, sprint_id: str) -> bool:
        """
        Check if participant can create a topic (rate limiting)
        
        Args:
            participant_id: The participant ID
            sprint_id: The sprint ID
            
        Returns:
            bool: True if allowed, False if rate limited
        """
        db = firestore.Client()
        
        # Get participant's topics in last 24 hours
        topics_ref = db.collection("sprints").document(sprint_id).collection("topics")
        query = topics_ref.where("participant_id", "==", participant_id)
        
        docs = list(query.stream())
        
        # Count topics in last 24 hours
        recent_topics = 0
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        for doc in docs:
            data = doc.to_dict()
            created_at = data.get("created_at")
            
            if created_at:
                if hasattr(created_at, 'timestamp'):
                    created_datetime = datetime.fromtimestamp(created_at.timestamp())
                else:
                    created_datetime = created_at
                
                if created_datetime > cutoff_time:
                    recent_topics += 1
        
        # Allow max 3 topics per 24 hours
        return recent_topics < 3
    
    @staticmethod
    def update_last_activity(topic_id: str, sprint_id: str) -> None:
        """
        Update topic's last activity timestamp
        
        Args:
            topic_id: The topic ID
            sprint_id: The sprint ID
        """
        try:
            db = firestore.Client()
            doc_ref = db.collection("sprints").document(sprint_id).collection("topics").document(topic_id)
            doc_ref.update({"last_activity_at": firestore.SERVER_TIMESTAMP})
        except Exception:
            # If document doesn't exist or Firestore not available, silently pass
            pass
    
    @staticmethod
    def get_support_count(topic_id: str, sprint_id: str) -> int:
        """
        Get support count for a topic
        
        Args:
            topic_id: The topic ID
            sprint_id: The sprint ID
            
        Returns:
            int: Support count
        """
        topic = TopicService.get_topic_by_id(topic_id, sprint_id)
        return topic.get("support_count", 0) if topic else 0
