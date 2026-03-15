import os

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from google.cloud import firestore
from pydantic import BaseModel, ValidationError

from models.sprint import (
    SprintCreate,
    SprintCreateResponse,
    SprintResponse,
    SprintUpdate,
)
from services.auth import AuthService
from services.sprint_service import SprintService
from services.lifecycle_service import LifecycleService
from routes.sprint_routes import router as sprint_router
from routes.participant_routes import router as participant_router
from routes.topic_routes import router as topic_router
from routes.support_routes import router as support_router
from routes.note_routes import router as note_router

app = FastAPI(
    title="Weigh-In Sprint API",
    description="Time-boxed feedback collection tool",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="../../public"), name="static")

db = firestore.Client(project=os.getenv("GCP_PROJECT_ID"))
auth_service = AuthService()
sprint_service = SprintService(db)
lifecycle_service = LifecycleService(db)

app.include_router(sprint_router)
app.include_router(participant_router)
app.include_router(topic_router)
app.include_router(support_router)
app.include_router(note_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/v1/status")
async def status():
    return {
        "status": "running",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "version": "0.1.0"
    }


# Authentication endpoints
class AdminTokenGenerateResponse(BaseModel):
    token: str
    token_hash: str


class AdminTokenValidateRequest(BaseModel):
    token: str
    token_hash: str


class AdminTokenValidateResponse(BaseModel):
    valid: bool


class SessionTokenGenerateRequest(BaseModel):
    participant_id: str
    sprint_id: str
    expires_in_seconds: int = 86400


class SessionTokenGenerateResponse(BaseModel):
    token: str


class SessionTokenValidateRequest(BaseModel):
    token: str


@app.post("/api/v1/auth/admin-token/generate", response_model=AdminTokenGenerateResponse)
async def generate_admin_token():
    """Generate a new admin token with bcrypt hash."""
    token, token_hash = auth_service.generate_admin_token()
    return AdminTokenGenerateResponse(token=token, token_hash=token_hash)


@app.post("/api/v1/auth/admin-token/validate", response_model=AdminTokenValidateResponse)
async def validate_admin_token(request: AdminTokenValidateRequest):
    """Validate an admin token against its hash."""
    valid = auth_service.validate_admin_token(request.token, request.token_hash)
    return AdminTokenValidateResponse(valid=valid)


@app.post("/api/v1/auth/session-token/generate", response_model=SessionTokenGenerateResponse)
async def generate_session_token(request: SessionTokenGenerateRequest):
    """Generate a JWT session token for a participant."""
    token = auth_service.generate_session_token(
        request.participant_id,
        request.sprint_id,
        request.expires_in_seconds
    )
    return SessionTokenGenerateResponse(token=token)


@app.post("/api/v1/auth/session-token/validate")
async def validate_session_token(request: SessionTokenValidateRequest):
    """Validate a session token and return payload."""
    result = auth_service.validate_session_token(request.token)
    return result


# Sprint CRUD endpoints
@app.post("/api/v1/sprints", response_model=SprintCreateResponse, status_code=201)
async def create_sprint(sprint_data: SprintCreate):
    """Create a new sprint."""
    try:
        base_url = os.getenv("BASE_URL", "https://weighin.link")
        result = sprint_service.create_sprint(sprint_data, base_url)
        return result
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/sprints/{sprint_id}", response_model=SprintResponse)
async def get_sprint(sprint_id: str):
    """Retrieve a sprint by ID (public view)."""
    sprint = sprint_service.get_sprint(sprint_id)
    if sprint is None:
        raise HTTPException(status_code=404, detail="Sprint not found")
    return sprint


class ArchiveSprintRequest(BaseModel):
    admin_token: str


@app.patch("/api/v1/sprints/{sprint_id}", response_model=SprintResponse)
async def update_sprint(sprint_id: str, update_data: SprintUpdate):
    """Update a sprint (requires admin token)."""
    if not update_data.admin_token:
        raise HTTPException(status_code=401, detail="Admin token required")

    try:
        sprint = sprint_service.update_sprint(sprint_id, update_data)
        if sprint is None:
            raise HTTPException(status_code=404, detail="Sprint not found")
        return sprint
    except PermissionError:
        raise HTTPException(status_code=403, detail="Invalid admin token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/sprints/{sprint_id}/archive", response_model=SprintResponse)
async def archive_sprint(sprint_id: str, request: ArchiveSprintRequest):
    """Archive a sprint (requires admin token)."""
    try:
        sprint = sprint_service.archive_sprint(sprint_id, request.admin_token)
        if sprint is None:
            raise HTTPException(status_code=404, detail="Sprint not found")
        return sprint
    except PermissionError:
        raise HTTPException(status_code=403, detail="Invalid admin token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/cron/update-sprint-states")
async def update_sprint_states():
    """
    Cron endpoint to check and update sprint states.
    Called by Cloud Scheduler hourly.
    """
    try:
        transitions = lifecycle_service.check_and_update_sprint_states()
        return {
            "status": "success",
            "transitions": transitions,
            "message": f"Updated {sum(transitions.values())} sprints"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
