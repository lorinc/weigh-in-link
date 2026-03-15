"""
Support allocation service.

Handles support budget tracking, allocation, and validation.
"""

from datetime import datetime
from typing import Dict, List, Optional
from google.cloud import firestore
from fastapi import HTTPException

from services.lifecycle_service import LifecycleService


class SupportService:
    """Service for managing support allocations."""
    
    def __init__(self, db: firestore.Client):
        self.db = db
        self.lifecycle_service = LifecycleService(db)
    
    def get_support_budget(self, sprint_id: str, participant_id: str) -> Dict:
        """
        Get participant's support budget information.
        
        Returns:
            - total_budget: Total supports allocated to participant
            - allocated: Number of supports currently allocated
            - remaining: Number of supports available
        """
        # Get sprint to find total budget
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        total_budget = sprint_data.get('support_budget', 5)
        
        # Calculate allocated supports
        allocations_ref = sprint_ref.collection('topics')
        allocated = 0
        
        for topic_doc in allocations_ref.stream():
            allocation_ref = topic_doc.reference.collection('support_allocations').document(participant_id)
            allocation_doc = allocation_ref.get()
            
            if allocation_doc.exists:
                allocation_data = allocation_doc.to_dict()
                allocated += allocation_data.get('support_count', 0)
        
        return {
            "total_budget": total_budget,
            "allocated": allocated,
            "remaining": total_budget - allocated
        }
    
    def add_support(
        self,
        sprint_id: str,
        topic_id: str,
        participant_id: str,
        support_count: int
    ) -> Dict:
        """
        Add supports to a topic.
        
        Validates:
        - Sprint is active
        - Topic exists and is not archived/removed
        - Participant has sufficient budget
        - Per-topic cap (max 2) not exceeded
        
        Returns updated allocation info.
        """
        if support_count < 1 or support_count > 2:
            raise HTTPException(status_code=422, detail="Support count must be 1 or 2")
        
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        allocation_ref = topic_ref.collection('support_allocations').document(participant_id)
        
        # Validate sprint is active
        sprint_doc = sprint_ref.get()
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        if not self.lifecycle_service.is_sprint_active(sprint_data):
            raise HTTPException(status_code=400, detail="Sprint is not active")
        
        # Validate topic exists and is not archived
        topic_doc = topic_ref.get()
        if not topic_doc.exists:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        topic_data = topic_doc.to_dict()
        if topic_data.get('is_archived', False):
            raise HTTPException(status_code=400, detail="Cannot add support to archived topic")
        if topic_data.get('is_removed', False):
            raise HTTPException(status_code=400, detail="Cannot add support to removed topic")
        
        # Check budget
        budget_info = self.get_support_budget(sprint_id, participant_id)
        if budget_info['remaining'] < support_count:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient support budget. Remaining: {budget_info['remaining']}"
            )
        
        # Check existing allocation and per-topic cap
        allocation_doc = allocation_ref.get()
        current_allocation = 0
        
        if allocation_doc.exists:
            allocation_data = allocation_doc.to_dict()
            current_allocation = allocation_data.get('support_count', 0)
        
        new_allocation = current_allocation + support_count
        
        if new_allocation > 2:
            raise HTTPException(
                status_code=400,
                detail="Cannot add more than 2 supports per topic"
            )
        
        # Use transaction to update both allocation and topic support count
        transaction = self.db.transaction()
        
        @firestore.transactional
        def update_in_transaction(transaction, allocation_ref, topic_ref):
            # Read topic first (all reads must happen before writes in Firestore transactions)
            topic_snapshot = topic_ref.get(transaction=transaction)
            current_topic_count = topic_snapshot.to_dict().get('support_count', 0)
            new_topic_count = current_topic_count + support_count
            
            # Now perform writes
            now = datetime.utcnow()
            allocation_data = {
                'support_count': new_allocation,
                'updated_at': now
            }
            
            if not allocation_doc.exists:
                allocation_data['created_at'] = now
            
            transaction.set(allocation_ref, allocation_data, merge=True)
            
            transaction.update(topic_ref, {
                'support_count': new_topic_count,
                'last_activity_at': now
            })
            
            return new_allocation, new_topic_count
        
        new_allocation, new_topic_count = update_in_transaction(transaction, allocation_ref, topic_ref)
        
        return {
            "support_count": new_allocation,
            "topic_support_count": new_topic_count
        }
    
    def remove_support(
        self,
        sprint_id: str,
        topic_id: str,
        participant_id: str,
        support_count: int
    ) -> Dict:
        """
        Remove supports from a topic.
        
        Validates:
        - Sprint is active
        - Topic exists
        - Participant has allocation on topic
        - Not removing more than allocated
        
        Returns updated allocation info.
        """
        if support_count < 1 or support_count > 2:
            raise HTTPException(status_code=422, detail="Support count must be 1 or 2")
        
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        allocation_ref = topic_ref.collection('support_allocations').document(participant_id)
        
        # Validate sprint is active
        sprint_doc = sprint_ref.get()
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        if not self.lifecycle_service.is_sprint_active(sprint_data):
            raise HTTPException(status_code=400, detail="Sprint is not active")
        
        # Validate topic exists
        topic_doc = topic_ref.get()
        if not topic_doc.exists:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        # Check existing allocation
        allocation_doc = allocation_ref.get()
        
        if not allocation_doc.exists:
            raise HTTPException(
                status_code=400,
                detail="No supports allocated to this topic"
            )
        
        allocation_data = allocation_doc.to_dict()
        current_allocation = allocation_data.get('support_count', 0)
        
        if support_count > current_allocation:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot remove more supports than allocated. Current: {current_allocation}"
            )
        
        new_allocation = current_allocation - support_count
        
        # Use transaction to update both allocation and topic support count
        transaction = self.db.transaction()
        
        @firestore.transactional
        def update_in_transaction(transaction, allocation_ref, topic_ref):
            now = datetime.utcnow()
            
            # Read topic data FIRST (before any writes) to avoid ReadAfterWriteError
            topic_snapshot = topic_ref.get(transaction=transaction)
            current_topic_count = topic_snapshot.to_dict().get('support_count', 0)
            new_topic_count = max(0, current_topic_count - support_count)
            
            # Now perform writes
            if new_allocation == 0:
                # Remove allocation document if no supports remain
                transaction.delete(allocation_ref)
            else:
                # Update allocation
                transaction.update(allocation_ref, {
                    'support_count': new_allocation,
                    'updated_at': now
                })
            
            # Update topic support count
            transaction.update(topic_ref, {
                'support_count': new_topic_count,
                'last_activity_at': now
            })
            
            return new_allocation, new_topic_count
        
        new_allocation, new_topic_count = update_in_transaction(transaction, allocation_ref, topic_ref)
        
        return {
            "support_count": new_allocation,
            "topic_support_count": new_topic_count
        }
    
    def get_participant_allocations(self, sprint_id: str, participant_id: str) -> Dict:
        """
        Get all support allocations for a participant in a sprint.
        
        Returns list of allocations with topic IDs and support counts.
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        
        # Validate sprint exists
        sprint_doc = sprint_ref.get()
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        allocations = []
        total_allocated = 0
        
        # Iterate through all topics to find participant's allocations
        topics_ref = sprint_ref.collection('topics')
        
        for topic_doc in topics_ref.stream():
            allocation_ref = topic_doc.reference.collection('support_allocations').document(participant_id)
            allocation_doc = allocation_ref.get()
            
            if allocation_doc.exists:
                allocation_data = allocation_doc.to_dict()
                support_count = allocation_data.get('support_count', 0)
                
                allocations.append({
                    'topic_id': topic_doc.id,
                    'support_count': support_count,
                    'created_at': allocation_data.get('created_at'),
                    'updated_at': allocation_data.get('updated_at')
                })
                
                total_allocated += support_count
        
        return {
            "allocations": allocations,
            "total_allocated": total_allocated
        }
