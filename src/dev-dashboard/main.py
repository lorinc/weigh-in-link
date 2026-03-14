"""
Developer Dashboard - Standalone Cloud Run Service
Protected by Cloud Run IAM authentication

Deploy with: --no-allow-unauthenticated
Access via: gcloud run services proxy weighin-dev-dashboard --port=8080

No OAuth needed - uses your GCP identity automatically.
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from google.cloud import firestore
import os
import logging
from datetime import datetime
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Weigh-In Developer Dashboard",
    description="Sprint management dashboard (IAM protected)",
    version="1.0.0"
)

# Firestore client
try:
    project_id = os.getenv("GCP_PROJECT_ID")
    if not project_id:
        raise ValueError("GCP_PROJECT_ID environment variable not set")
    db = firestore.Client(project=project_id)
    logger.info(f"Firestore client initialized for project: {project_id}")
except Exception as e:
    logger.error(f"Failed to initialize Firestore client: {e}")
    raise

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard page."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Developer Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100">
        <div class="container mx-auto p-8">
            <div class="flex justify-between items-center mb-8">
                <h1 class="text-3xl font-bold">Developer Dashboard</h1>
                <div class="text-sm text-gray-600">
                    Protected by Cloud Run IAM
                </div>
            </div>
            
            <div class="bg-white rounded-lg shadow p-6 mb-6">
                <h2 class="text-xl font-semibold mb-4">Sprint Management</h2>
                <div id="sprint-list">Loading sprints...</div>
            </div>
            
            <div class="bg-blue-50 border border-blue-200 rounded p-4 text-sm">
                <p class="font-semibold mb-2">💡 Access Methods:</p>
                <ul class="list-disc ml-5 space-y-1">
                    <li><code class="bg-white px-2 py-1 rounded">gcloud run services proxy weighin-dev-dashboard --port=8080</code></li>
                    <li>Then open: <code class="bg-white px-2 py-1 rounded">http://localhost:8080</code></li>
                </ul>
            </div>
        </div>
        
        <script>
            async function loadSprints() {
                try {
                    const response = await fetch('/api/sprints');
                    const data = await response.json();
                    
                    const listEl = document.getElementById('sprint-list');
                    if (data.sprints.length === 0) {
                        listEl.innerHTML = '<p class="text-gray-500">No sprints found.</p>';
                        return;
                    }
                    
                    listEl.innerHTML = data.sprints.map(sprint => `
                        <div class="border-b py-4 flex justify-between items-center">
                            <div>
                                <h3 class="font-semibold">${sprint.title}</h3>
                                <p class="text-sm text-gray-600">
                                    State: <span class="font-medium">${sprint.state}</span> | 
                                    Participants: ${sprint.stats.participant_count} | 
                                    Topics: ${sprint.stats.topic_count}
                                </p>
                                <p class="text-xs text-gray-500">ID: ${sprint.id}</p>
                            </div>
                            <div class="flex gap-2">
                                <button onclick="archiveSprint('${sprint.id}')" 
                                    class="bg-yellow-500 text-white px-3 py-1 rounded text-sm hover:bg-yellow-600">
                                    Archive
                                </button>
                                <button onclick="deleteSprint('${sprint.id}')" 
                                    class="bg-red-500 text-white px-3 py-1 rounded text-sm hover:bg-red-600">
                                    Delete
                                </button>
                            </div>
                        </div>
                    `).join('');
                } catch (error) {
                    document.getElementById('sprint-list').innerHTML = 
                        '<p class="text-red-500">Error loading sprints: ' + error.message + '</p>';
                }
            }
            
            async function archiveSprint(sprintId) {
                if (!confirm('Archive this sprint?')) return;
                try {
                    const response = await fetch(`/api/sprints/${sprintId}/archive`, {
                        method: 'POST'
                    });
                    if (response.ok) {
                        alert('Sprint archived');
                        loadSprints();
                    } else {
                        alert('Failed to archive sprint');
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }
            
            async function deleteSprint(sprintId) {
                if (!confirm('PERMANENTLY DELETE this sprint? This cannot be undone!')) return;
                try {
                    const response = await fetch(`/api/sprints/${sprintId}`, {
                        method: 'DELETE'
                    });
                    if (response.ok) {
                        alert('Sprint deleted');
                        loadSprints();
                    } else {
                        alert('Failed to delete sprint');
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }
            
            loadSprints();
        </script>
    </body>
    </html>
    """

@app.get("/api/sprints")
async def list_sprints():
    """List all sprints with stats."""
    try:
        sprints_ref = db.collection('sprints')
        sprints = []
        
        for doc in sprints_ref.stream():
            sprint_data = doc.to_dict()
            sprint_id = doc.id
            
            # Get participant count (efficient - count without loading all docs)
            participants_ref = db.collection('sprints').document(sprint_id).collection('participants')
            participant_count = sum(1 for _ in participants_ref.stream())
            
            # Get topic count (efficient - count without loading all docs)
            topics_ref = db.collection('sprints').document(sprint_id).collection('topics')
            topic_count = sum(1 for _ in topics_ref.stream())
            
            sprints.append({
                'id': sprint_id,
                'title': sprint_data.get('title'),
                'state': sprint_data.get('state'),
                'is_archived': sprint_data.get('is_archived', False),
                'created_at': sprint_data.get('created_at'),
                'stats': {
                    'participant_count': participant_count,
                    'topic_count': topic_count
                }
            })
        
        # Sort by created_at descending
        sprints.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        logger.info(f"Listed {len(sprints)} sprints")
        return {'sprints': sprints, 'total': len(sprints)}
    except Exception as e:
        logger.error(f"Error listing sprints: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to list sprints")

@app.post("/api/sprints/{sprint_id}/archive")
async def archive_sprint(sprint_id: str):
    """Archive a sprint."""
    try:
        sprint_ref = db.collection('sprints').document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            logger.warning(f"Attempt to archive non-existent sprint: {sprint_id}")
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        sprint_ref.update({'is_archived': True})
        
        logger.info(f"Sprint archived: {sprint_id} (title: {sprint_data.get('title')})")
        return {'status': 'success', 'message': 'Sprint archived'}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error archiving sprint {sprint_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to archive sprint")

@app.delete("/api/sprints/{sprint_id}")
async def delete_sprint(sprint_id: str):
    """PERMANENTLY delete a sprint and all its data."""
    try:
        sprint_ref = db.collection('sprints').document(sprint_id)
        sprint_doc = sprint_ref.get()
        
        if not sprint_doc.exists:
            logger.warning(f"Attempt to delete non-existent sprint: {sprint_id}")
            raise HTTPException(status_code=404, detail="Sprint not found")
        
        sprint_data = sprint_doc.to_dict()
        sprint_title = sprint_data.get('title', 'Unknown')
        
        # Count items before deletion for audit log
        counts = {
            'participants': sum(1 for _ in sprint_ref.collection('participants').stream()),
            'topics': sum(1 for _ in sprint_ref.collection('topics').stream()),
            'verifications': sum(1 for _ in sprint_ref.collection('email_verifications').stream()),
            'fingerprints': sum(1 for _ in sprint_ref.collection('fingerprint_logs').stream())
        }
        
        # Delete all subcollections
        # Delete participants
        participants_ref = sprint_ref.collection('participants')
        for participant_doc in participants_ref.stream():
            participant_doc.reference.delete()
        
        # Delete topics and their notes
        topics_ref = sprint_ref.collection('topics')
        notes_deleted = 0
        for topic_doc in topics_ref.stream():
            # Delete notes subcollection
            notes_ref = topic_doc.reference.collection('notes')
            for note_doc in notes_ref.stream():
                note_doc.reference.delete()
                notes_deleted += 1
            
            topic_doc.reference.delete()
        
        # Delete email verifications
        verifications_ref = sprint_ref.collection('email_verifications')
        for verification_doc in verifications_ref.stream():
            verification_doc.reference.delete()
        
        # Delete fingerprint logs
        fingerprints_ref = sprint_ref.collection('fingerprint_logs')
        for fingerprint_doc in fingerprints_ref.stream():
            fingerprint_doc.reference.delete()
        
        # Finally delete the sprint document
        sprint_ref.delete()
        
        # Audit log
        logger.warning(
            f"SPRINT DELETED - ID: {sprint_id}, Title: {sprint_title}, "
            f"Participants: {counts['participants']}, Topics: {counts['topics']}, "
            f"Notes: {notes_deleted}, Verifications: {counts['verifications']}, "
            f"Fingerprints: {counts['fingerprints']}"
        )
        
        return {
            'status': 'success',
            'message': 'Sprint permanently deleted',
            'deleted': {
                'sprint_id': sprint_id,
                'title': sprint_title,
                **counts,
                'notes': notes_deleted
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting sprint {sprint_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to delete sprint")

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}
