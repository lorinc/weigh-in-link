"""
Note service.

Handles participant and creator notes on topics.
"""

import random
from datetime import datetime
from typing import Dict, List, Optional
from google.cloud import firestore
from fastapi import HTTPException

from services.lifecycle_service import LifecycleService


class NoteService:
    """Service for managing notes on topics."""
    
    def __init__(self, db: firestore.Client):
        self.db = db
        self.lifecycle_service = LifecycleService(db)
    
    def create_participant_note(
        self,
        sprint_id: str,
        topic_id: str,
        participant_id: str,
        body: str
    ) -> Dict:
        """
        Create a participant note on a topic.
        
        Validates:
        - Sprint is active
        - Topic exists and is not archived/removed
        - Participant doesn't already have a note on this topic
        
        Returns created note data.
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        note_ref = topic_ref.collection('participant_notes').document(participant_id)
        
        # Validate sprint is active
        sprint_doc = sprint_ref.get()
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        if not self.lifecycle_service.is_sprint_active(sprint_data):
            raise HTTPException(status_code=400, detail="Sprint is closed")
        
        # Validate topic exists and is not archived/removed
        topic_doc = topic_ref.get()
        if not topic_doc.exists:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        topic_data = topic_doc.to_dict()
        if topic_data.get('is_archived', False):
            raise HTTPException(status_code=400, detail="Cannot add note to archived topic")
        if topic_data.get('is_removed', False):
            raise HTTPException(status_code=400, detail="Cannot add note to removed topic")
        
        # Check if participant already has a note
        note_doc = note_ref.get()
        if note_doc.exists:
            raise HTTPException(
                status_code=400,
                detail="Participant already has a note on this topic"
            )
        
        # Create note
        now = datetime.utcnow()
        note_data = {
            'body': body.strip(),
            'created_at': now,
            'updated_at': now,
            'edit_count': 0,
            'is_removed': False
        }
        
        note_ref.set(note_data)
        
        return {
            'participant_id': participant_id,
            'body': body.strip(),
            'created_at': now,
            'updated_at': now,
            'edit_count': 0
        }
    
    def update_participant_note(
        self,
        sprint_id: str,
        topic_id: str,
        participant_id: str,
        body: str
    ) -> Dict:
        """
        Update a participant's note on a topic.
        
        Validates:
        - Sprint is active
        - Note exists
        
        Returns updated note data.
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        note_ref = topic_ref.collection('participant_notes').document(participant_id)
        
        # Validate sprint is active
        sprint_doc = sprint_ref.get()
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        if not self.lifecycle_service.is_sprint_active(sprint_data):
            raise HTTPException(status_code=400, detail="Sprint is closed")
        
        # Check if note exists
        note_doc = note_ref.get()
        if not note_doc.exists:
            raise HTTPException(status_code=404, detail="Note not found")
        
        # Update note
        note_data = note_doc.to_dict()
        now = datetime.utcnow()
        
        updated_data = {
            'body': body.strip(),
            'updated_at': now,
            'edit_count': note_data.get('edit_count', 0) + 1
        }
        
        note_ref.update(updated_data)
        
        return {
            'participant_id': participant_id,
            'body': body.strip(),
            'created_at': note_data.get('created_at'),
            'updated_at': now,
            'edit_count': updated_data['edit_count']
        }
    
    def create_creator_note(
        self,
        sprint_id: str,
        topic_id: str,
        body: str
    ) -> Dict:
        """
        Create a creator note on a topic.
        
        Creator can add notes even after sprint closes.
        
        Returns created note data.
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        
        # Validate sprint exists
        sprint_doc = sprint_ref.get()
        if not sprint_doc.exists:
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        # Validate topic exists
        topic_doc = topic_ref.get()
        if not topic_doc.exists:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        # Create note
        now = datetime.utcnow()
        note_data = {
            'body': body.strip(),
            'created_at': now,
            'updated_at': now
        }
        
        note_ref = topic_ref.collection('creator_notes').document()
        note_ref.set(note_data)
        
        return {
            'note_id': note_ref.id,
            'body': body.strip(),
            'created_at': now,
            'updated_at': now
        }
    
    def update_creator_note(
        self,
        sprint_id: str,
        topic_id: str,
        note_id: str,
        body: str
    ) -> Dict:
        """
        Update a creator note.
        
        Returns updated note data.
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        note_ref = topic_ref.collection('creator_notes').document(note_id)
        
        # Check if note exists
        note_doc = note_ref.get()
        if not note_doc.exists:
            raise HTTPException(status_code=404, detail="Creator note not found")
        
        # Update note
        note_data = note_doc.to_dict()
        now = datetime.utcnow()
        
        updated_data = {
            'body': body.strip(),
            'updated_at': now
        }
        
        note_ref.update(updated_data)
        
        return {
            'note_id': note_id,
            'body': body.strip(),
            'created_at': note_data.get('created_at'),
            'updated_at': now
        }
    
    def get_topic_notes(
        self,
        sprint_id: str,
        topic_id: str
    ) -> Dict:
        """
        Get all notes for a topic.
        
        Returns creator notes (pinned at top) and participant notes (random order).
        """
        sprint_ref = self.db.collection('sprints').document(sprint_id)
        topic_ref = sprint_ref.collection('topics').document(topic_id)
        
        # Validate topic exists
        topic_doc = topic_ref.get()
        if not topic_doc.exists:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        # Get creator notes
        creator_notes = []
        creator_notes_ref = topic_ref.collection('creator_notes')
        for note_doc in creator_notes_ref.stream():
            note_data = note_doc.to_dict()
            creator_notes.append({
                'note_id': note_doc.id,
                'body': note_data.get('body'),
                'created_at': note_data.get('created_at'),
                'updated_at': note_data.get('updated_at')
            })
        
        # Get participant notes (exclude removed)
        participant_notes = []
        participant_notes_ref = topic_ref.collection('participant_notes')
        for note_doc in participant_notes_ref.stream():
            note_data = note_doc.to_dict()
            
            if not note_data.get('is_removed', False):
                # Get participant pseudonym
                participant_ref = sprint_ref.collection('participants').document(note_doc.id)
                participant_doc = participant_ref.get()
                pseudonym = "Unknown"
                if participant_doc.exists:
                    pseudonym = participant_doc.to_dict().get('pseudonym', 'Unknown')
                
                participant_notes.append({
                    'participant_id': note_doc.id,
                    'pseudonym': pseudonym,
                    'body': note_data.get('body'),
                    'created_at': note_data.get('created_at'),
                    'updated_at': note_data.get('updated_at'),
                    'edit_count': note_data.get('edit_count', 0),
                    'is_removed': False
                })
        
        # Randomize participant notes order
        random.shuffle(participant_notes)
        
        return {
            'creator_notes': creator_notes,
            'participant_notes': participant_notes,
            'total_count': len(creator_notes) + len(participant_notes)
        }
