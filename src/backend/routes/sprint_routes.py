import os
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from google.cloud import firestore

from services.auth import AuthService

router = APIRouter()

# Determine template directory based on environment
# In production (Docker), templates are at /app/templates
# In local dev, templates are at src/backend/templates
template_dir = Path("templates") if Path("templates").exists() else Path("src/backend/templates")
templates = Jinja2Templates(directory=str(template_dir))

auth_service = AuthService()


def get_sprint_state(starts_at: datetime, ends_at: datetime) -> str:
    """Determine sprint state based on current time."""
    now = datetime.now(timezone.utc)
    
    if now < starts_at:
        return "scheduled"
    elif now >= starts_at and now < ends_at:
        return "active"
    else:
        return "closed"


def calculate_time_remaining(ends_at: datetime) -> str:
    """Calculate human-readable time remaining."""
    now = datetime.now(timezone.utc)
    
    if now >= ends_at:
        return "Closed"
    
    delta = ends_at - now
    days = delta.days
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60
    
    if days > 0:
        return f"{days}d {hours}h"
    elif hours > 0:
        return f"{hours}h {minutes}m"
    else:
        return f"{minutes}m"


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render sprint creation form."""
    return templates.TemplateResponse("sprint/create.html", {"request": request})


@router.get("/sprint/{sprint_id}", response_class=HTMLResponse)
async def sprint_view(request: Request, sprint_id: str):
    """Render participant/visitor view of sprint."""
    db = firestore.Client()
    sprint_ref = db.collection("sprints").document(sprint_id)
    sprint_doc = sprint_ref.get()
    
    if not sprint_doc.exists:
        raise HTTPException(status_code=404, detail="Sprint not found")
    
    sprint_data = sprint_doc.to_dict()
    
    starts_at = sprint_data["starts_at"]
    ends_at = sprint_data["ends_at"]
    sprint_state = get_sprint_state(starts_at, ends_at)
    time_remaining = calculate_time_remaining(ends_at)
    
    participants_count = len(list(sprint_ref.collection("participants").stream()))
    topics_count = len(list(sprint_ref.collection("topics").stream()))
    
    return templates.TemplateResponse("sprint/view.html", {
        "request": request,
        "sprint_id": sprint_id,
        "sprint": sprint_data,
        "sprint_state": sprint_state,
        "time_remaining": time_remaining,
        "stats": {
            "participant_count": participants_count,
            "topic_count": topics_count
        }
    })


@router.get("/sprint/{sprint_id}/confirmation", response_class=HTMLResponse)
async def sprint_confirmation(request: Request, sprint_id: str, admin_token: str):
    """Render sprint creation confirmation page."""
    db = firestore.Client()
    sprint_ref = db.collection("sprints").document(sprint_id)
    sprint_doc = sprint_ref.get()
    
    if not sprint_doc.exists:
        raise HTTPException(status_code=404, detail="Sprint not found")
    
    sprint_data = sprint_doc.to_dict()
    
    base_url = request.base_url.scheme + "://" + request.base_url.netloc
    public_url = f"{base_url}/sprint/{sprint_id}"
    admin_url = f"{base_url}/sprint/{sprint_id}/admin/{admin_token}"
    
    return templates.TemplateResponse("sprint/confirmation.html", {
        "request": request,
        "sprint_id": sprint_id,
        "sprint": sprint_data,
        "public_url": public_url,
        "admin_url": admin_url
    })


@router.get("/sprint/{sprint_id}/admin/{admin_token}", response_class=HTMLResponse)
async def admin_dashboard(request: Request, sprint_id: str, admin_token: str):
    """Render admin dashboard."""
    db = firestore.Client()
    sprint_ref = db.collection("sprints").document(sprint_id)
    sprint_doc = sprint_ref.get()
    
    if not sprint_doc.exists:
        raise HTTPException(status_code=404, detail="Sprint not found")
    
    sprint_data = sprint_doc.to_dict()
    
    valid = auth_service.validate_admin_token(admin_token, sprint_data["admin_token_hash"])
    if not valid:
        raise HTTPException(status_code=403, detail="Invalid admin token")
    
    starts_at = sprint_data["starts_at"]
    ends_at = sprint_data["ends_at"]
    sprint_state = get_sprint_state(starts_at, ends_at)
    time_remaining = calculate_time_remaining(ends_at)
    can_edit = sprint_state == "scheduled"
    
    participants_count = len(list(sprint_ref.collection("participants").stream()))
    topics_count = len(list(sprint_ref.collection("topics").stream()))
    
    total_supports = 0
    for topic in sprint_ref.collection("topics").stream():
        topic_data = topic.to_dict()
        total_supports += topic_data.get("support_count", 0)
    
    base_url = request.base_url.scheme + "://" + request.base_url.netloc
    public_url = f"{base_url}/sprint/{sprint_id}"
    
    return templates.TemplateResponse("sprint/admin_dashboard.html", {
        "request": request,
        "sprint_id": sprint_id,
        "sprint": sprint_data,
        "admin_token": admin_token,
        "sprint_state": sprint_state,
        "can_edit": can_edit,
        "time_remaining": time_remaining,
        "public_url": public_url,
        "stats": {
            "participant_count": participants_count,
            "topic_count": topics_count,
            "total_supports": total_supports
        }
    })


@router.get("/sprint/{sprint_id}/admin/{admin_token}/edit", response_class=HTMLResponse)
async def edit_sprint_page(request: Request, sprint_id: str, admin_token: str):
    """Render sprint edit form."""
    db = firestore.Client()
    sprint_ref = db.collection("sprints").document(sprint_id)
    sprint_doc = sprint_ref.get()
    
    if not sprint_doc.exists:
        raise HTTPException(status_code=404, detail="Sprint not found")
    
    sprint_data = sprint_doc.to_dict()
    
    valid = auth_service.validate_admin_token(admin_token, sprint_data["admin_token_hash"])
    if not valid:
        raise HTTPException(status_code=403, detail="Invalid admin token")
    
    starts_at = sprint_data["starts_at"]
    ends_at = sprint_data["ends_at"]
    sprint_state = get_sprint_state(starts_at, ends_at)
    can_edit = sprint_state == "scheduled"
    
    sprint_data["starts_at_local"] = starts_at.strftime("%Y-%m-%dT%H:%M")
    sprint_data["ends_at_local"] = ends_at.strftime("%Y-%m-%dT%H:%M")
    
    return templates.TemplateResponse("sprint/edit.html", {
        "request": request,
        "sprint_id": sprint_id,
        "sprint": sprint_data,
        "admin_token": admin_token,
        "can_edit": can_edit
    })
