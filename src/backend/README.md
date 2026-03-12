# Weigh-In Sprint - Backend API

FastAPI backend for Weigh-In Sprint feedback collection tool.

## Tech Stack

- **Python 3.11+**
- **FastAPI** - Modern, fast web framework
- **Firestore** - NoSQL database
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

## Dependencies

Only **6 production dependencies** (vs 400+ with Node.js):
- fastapi
- uvicorn
- google-cloud-firestore
- pydantic
- pydantic-settings
- python-multipart

## Local Development

### Prerequisites

- Python 3.11 or higher
- GCP project with Firestore enabled
- Service account credentials (for local development)

### Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your project ID

# Set GCP credentials (for local development)
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
```

### Run

```bash
# Development server with auto-reload
uvicorn main:app --reload --port 8080

# Production server
uvicorn main:app --host 0.0.0.0 --port 8080
```

### Test

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=. --cov-report=html
```

### Lint

```bash
# Format and lint
ruff check .
ruff format .
```

## API Documentation

Once running, visit:
- **Swagger UI:** http://localhost:8080/docs
- **ReDoc:** http://localhost:8080/redoc
- **OpenAPI JSON:** http://localhost:8080/openapi.json

## Project Structure

```
src/backend/
├── main.py              # FastAPI application entry point
├── requirements.txt     # Production dependencies
├── requirements-dev.txt # Development dependencies
├── .env.example         # Environment variables template
└── README.md           # This file
```

## Deployment

Deployed to Google Cloud Run via Cloud Build pipeline.

See `infrastructure/docker/backend.Dockerfile` for container configuration.

## Why Python?

For a POC with 200 users/day:
- **Minimal dependencies** (6 vs 400+)
- **Smaller containers** (~100MB vs ~500MB)
- **Faster builds** (seconds vs minutes)
- **Fewer vulnerabilities** to monitor
- **Simpler maintenance**
- **Better for data processing** if needed later
