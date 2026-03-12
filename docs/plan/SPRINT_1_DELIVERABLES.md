# Sprint 1 Deliverables - Foundation & Database

## Overview

Sprint 1 establishes the foundation for the Weigh-In Sprint application with:
- Firestore database schema implementation
- FastAPI backend with authentication
- Sprint CRUD operations
- Comprehensive test coverage

## Completed Features

### 1. Firestore Schema Implementation

**Collections and Subcollections:**
- `sprints/` - Main sprint collection
  - `participants/` - Participant data per sprint
  - `topics/` - Topics created in sprint
    - `support_allocations/` - Support distribution per topic
    - `participant_notes/` - Participant notes on topics
    - `creator_notes/` - Sprint creator notes
  - `reports/` - Content reports
  - `fingerprint_logs/` - Browser fingerprint tracking

**Files:**
- `infrastructure/firestore/firestore.rules` - Security rules
- `infrastructure/firestore/firestore.indexes.json` - Composite indexes

### 2. Authentication System

**Admin Tokens:**
- 256-bit cryptographically secure token generation
- Bcrypt hashing for secure storage
- Token validation for admin operations

**Session Tokens:**
- JWT-based session tokens for participants
- Participant ID and sprint ID in payload
- Configurable expiration (default 24 hours)
- Signature validation and expiration checking

**Implementation:**
- `src/backend/services/auth.py` - Authentication service
- Endpoints:
  - `POST /api/v1/auth/admin-token/generate`
  - `POST /api/v1/auth/admin-token/validate`
  - `POST /api/v1/auth/session-token/generate`
  - `POST /api/v1/auth/session-token/validate`

### 3. Sprint CRUD Operations

**Endpoints:**
- `POST /api/v1/sprints` - Create new sprint
- `GET /api/v1/sprints/{sprint_id}` - Retrieve sprint (public view)
- `PATCH /api/v1/sprints/{sprint_id}` - Update sprint (requires admin token)
- `POST /api/v1/sprints/{sprint_id}/archive` - Archive sprint (requires admin token)

**Features:**
- Input validation (Pydantic models)
- Date constraint validation (end after start)
- Support budget validation (1-10)
- Admin token authorization
- Public/admin URL generation

**Implementation:**
- `src/backend/models/sprint.py` - Data models
- `src/backend/services/sprint_service.py` - Business logic
- `src/backend/main.py` - FastAPI endpoints

### 4. Test Coverage

**UAT Tests (tests/uat/sprint-1/):**
- `database-schema.test.js` - Firestore schema validation (15 tests)
- `api-health.test.js` - API health checks (5 tests)
- `auth-tokens.test.js` - Authentication tests (8 tests)
- `sprint-crud.test.js` - Sprint CRUD tests (10 tests)

**Unit Tests (src/backend/tests/):**
- `test_auth.py` - Authentication service tests
- `test_sprint_models.py` - Data model validation tests

**Total Tests:** 38 UAT tests + unit tests

## Dependencies Added

**Production:**
- `bcrypt==4.1.2` - Password hashing
- `PyJWT==2.8.0` - JWT token generation/validation

**Development:**
- `pytest-cov==4.1.0` - Code coverage reporting

## File Structure

```
src/backend/
├── models/
│   ├── __init__.py
│   └── sprint.py              # Sprint data models
├── services/
│   ├── __init__.py
│   ├── auth.py                # Authentication service
│   └── sprint_service.py      # Sprint CRUD service
├── tests/
│   ├── __init__.py
│   ├── test_auth.py           # Auth unit tests
│   └── test_sprint_models.py  # Model unit tests
├── main.py                     # FastAPI application
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
└── pytest.ini                  # Pytest configuration

infrastructure/firestore/
├── firestore.rules             # Security rules
└── firestore.indexes.json      # Composite indexes

tests/uat/sprint-1/
├── database-schema.test.js     # Schema validation tests
├── api-health.test.js          # Health check tests
├── auth-tokens.test.js         # Authentication tests
└── sprint-crud.test.js         # CRUD operation tests
```

## API Documentation

Once the backend is running, API documentation is available at:
- **Swagger UI:** http://localhost:8080/docs
- **ReDoc:** http://localhost:8080/redoc

## Running Tests

### Backend Unit Tests
```bash
cd src/backend
pip install -r requirements-dev.txt
pytest
```

### UAT Tests
```bash
cd tests/uat/sprint-1
npm install
./run-all.sh
```

## Deployment

### Firestore Security Rules
```bash
firebase deploy --only firestore:rules
```

### Firestore Indexes
```bash
firebase deploy --only firestore:indexes
```

### Backend API
Deployed via Cloud Build to Cloud Run (see `infrastructure/cloudbuild/`)

## Acceptance Criteria Status

- [x] Firestore database configured
- [x] API health endpoint returns 200
- [x] Firestore collections and subcollections created with correct schema
- [x] Firestore security rules implemented
- [x] Composite indexes configured
- [x] Admin token generation and validation works
- [x] Session token generation and validation works
- [x] Sprint CRUD endpoints functional

## Next Steps (Sprint 2)

1. Sprint creation UI (frontend)
2. Admin dashboard
3. Sprint lifecycle management (state transitions)
4. Email verification system

## Technical Decisions

### Why Firestore?
- Free tier covers POC usage (~200 users/day)
- Fully managed (no database administration)
- Real-time updates built-in
- Auto-scaling
- Simple queries sufficient for requirements

### Why FastAPI?
- Modern Python framework with automatic API documentation
- Built-in data validation (Pydantic)
- Async support for better performance
- Minimal dependencies (6 production deps vs 400+ with Node.js)

### Why bcrypt for admin tokens?
- Industry standard for password hashing
- Configurable work factor for future-proofing
- Resistant to rainbow table attacks

### Why JWT for session tokens?
- Stateless authentication
- Self-contained (no database lookup needed)
- Standard format with good library support
- Built-in expiration handling

## Known Limitations

1. **No frontend yet** - Sprint 2 will add UI
2. **No email verification** - Sprint 2 feature
3. **No participant management** - Sprint 3 feature
4. **No topic creation** - Sprint 3 feature
5. **No support allocation** - Sprint 4 feature

## Security Considerations

- Admin tokens use 256-bit entropy (cryptographically secure)
- Admin token hashes stored with bcrypt (not plain text)
- Session tokens signed with HS256 algorithm
- JWT secret key configurable via environment variable
- Firestore security rules enforce access control
- CORS configured (currently permissive for development)

## Performance Notes

- Firestore queries optimized with composite indexes
- Support count denormalized for efficient querying
- JWT validation is stateless (no database lookup)
- API responses exclude sensitive data (admin_token_hash)

## Monitoring

Health check endpoints:
- `GET /health` - Basic health check
- `GET /api/v1/status` - System status with environment info

## Documentation References

- [Firestore Data Model](../specs/FIRESTORE_DATA_MODEL.md)
- [Architecture](../specs/architecture_gcp.md)
- [Functional Spec](../specs/weighin_sprint_functional_spec.md)
- [Testing Strategy](../TESTING_STRATEGY.md)
- [Roadmap](../plan/ROADMAP.md)
