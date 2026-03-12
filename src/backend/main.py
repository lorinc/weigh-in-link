from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from google.cloud import firestore
import os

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

db = firestore.Client(project=os.getenv("FIRESTORE_PROJECT"))


@app.get("/")
async def root():
    return {"message": "Weigh-In Sprint API"}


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
