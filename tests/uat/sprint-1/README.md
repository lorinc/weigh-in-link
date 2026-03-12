# Sprint 1 UAT - Foundation & Database

## Purpose

Validate that the Firestore database schema and API foundation are correctly implemented and meet all acceptance criteria.

**Note:** Infrastructure setup (GCP, Cloud Run, Firestore, CI/CD) was completed in Sprint 0.

## Acceptance Criteria

- [x] Firestore database configured (completed in Sprint 0)
- [x] API health endpoint returns 200 (completed in Sprint 0)
- [ ] Firestore collections and subcollections created with correct schema
- [ ] Firestore security rules implemented
- [ ] Composite indexes configured
- [ ] Admin token generation and validation works
- [ ] Session token generation and validation works
- [ ] Sprint CRUD endpoints functional

## Prerequisites

### Environment
- Python 3.11+
- Google Cloud SDK (gcloud)
- Firestore emulator (for local testing)
- Node.js 18+ (for test runner)
- npm or yarn installed

### Environment Variables
Create `.env.test` file:
```bash
FIRESTORE_EMULATOR_HOST=localhost:8080
GCP_PROJECT_ID=weigh-in-link
ENVIRONMENT=test
API_PORT=8080
```

### Setup
```bash
# Start Firestore emulator
gcloud emulators firestore start --host-port=localhost:8080 &

# Install test dependencies
npm install

# Install Python backend dependencies
cd ../../../src/backend
pip install -r requirements-dev.txt
cd -

# Start backend API (in test mode)
cd ../../../src/backend
uvicorn main:app --port 8080 --reload &
cd -
```

## Test Files

### 1. firestore-schema.test.js
**Purpose:** Validates Firestore schema matches specification  
**Tests:** 15  
**Duration:** ~2s

Validates:
- All collections exist
- Subcollection structure
- Document field types
- Required fields
- Composite indexes
- Security rules

### 2. api-health.test.js
**Purpose:** Tests API availability and basic responses  
**Tests:** 5  
**Duration:** ~1s

Validates:
- Health check endpoint
- API version endpoint
- Error handling
- Response formats

### 3. auth-tokens.test.js
**Purpose:** Tests token generation and validation  
**Tests:** 8  
**Duration:** ~1s

Validates:
- Admin token generation (256-bit entropy)
- Admin token hashing (bcrypt)
- Admin token validation
- Session token generation (JWT)
- Session token validation
- Token expiration

### 4. sprint-crud.test.js
**Purpose:** Tests sprint CRUD operations  
**Tests:** 10  
**Duration:** ~2s

Validates:
- Sprint creation via API
- Sprint document stored in Firestore
- Sprint retrieval by ID
- Sprint update with admin token
- Sprint deletion/archival

## How to Run

### Run All Tests
```bash
./run-all.sh
```

This will:
1. Clean test database
2. Run migrations
3. Execute all test suites
4. Generate coverage report
5. Create artifacts

### Run Individual Test Suites
```bash
# Firestore schema tests
npm test -- firestore-schema.test.js --verbose

# API health tests
npm test -- api-health.test.js --verbose

# Auth token tests
npm test -- auth-tokens.test.js --verbose

# Sprint CRUD tests
npm test -- sprint-crud.test.js --verbose
```

### Run with Coverage
```bash
npm test -- --coverage
```

### Run in Watch Mode (Development)
```bash
npm test -- --watch
```

## Expected Output

### Console Output
```
Sprint 1 UAT - Foundation & Database
====================================

Starting Firestore emulator...
✓ Firestore emulator running on localhost:8080

Starting backend API...
✓ Backend API running on localhost:8080

Running test suites...

 PASS  ./firestore-schema.test.js
  Firestore Schema Validation
    Sprint Collection
      ✓ collection exists (45ms)
      ✓ has required fields: title, welcome_message, starts_at, ends_at (12ms)
      ✓ support_budget defaults to 5 (8ms)
      ✓ admin_token_hash is hashed (7ms)
    Participants Subcollection
      ✓ subcollection exists under sprint (8ms)
      ✓ has required fields: name, pseudonym, fingerprint_hash (10ms)
      ✓ pseudonym is unique within sprint (9ms)
    Topics Subcollection
      ✓ subcollection exists under sprint (7ms)
      ✓ body field length validated (200-500 chars) (11ms)
    Support Allocations Subcollection
      ✓ subcollection exists under topic (6ms)
      ✓ support_count is 1-2 (8ms)

 PASS  ./api-health.test.js
  API Health Checks
    ✓ GET /health returns 200 (123ms)
    ✓ GET /health returns correct format (45ms)
    ✓ GET /api/v1/status returns system info (67ms)
    ✓ GET /api/v1/status includes database status (89ms)
    ✓ Invalid route returns 404 (34ms)

 PASS  ./auth-tokens.test.js
  Authentication Tokens
    Admin Tokens
      ✓ generates token with 256-bit entropy (23ms)
      ✓ hashes token with bcrypt (156ms)
      ✓ validates correct token (178ms)
      ✓ rejects incorrect token (165ms)
      ✓ rejects expired token (45ms)
    Session Tokens
      ✓ generates JWT with participant ID (34ms)
      ✓ validates correct session token (28ms)
      ✓ rejects tampered session token (31ms)

Test Suites: 4 passed, 4 total
Tests:       38 passed, 38 total
Snapshots:   0 total
Time:        5.142s

Coverage:
  Statements   : 89.2% ( 245/275 )
  Branches     : 84.1% ( 58/69 )
  Functions    : 92.5% ( 37/40 )
  Lines        : 88.3% ( 221/250 )

Generating artifacts...
✓ test-results.json created
✓ coverage-report.html created
✓ firestore-schema-export.json created
✓ security-rules.txt created

All tests passed! ✓
```

### Exit Codes
- `0` - All tests passed
- `1` - One or more tests failed
- `2` - Test execution error

## Artifacts

After running tests, the following artifacts are generated in `artifacts/`:

### 1. test-results.json
Machine-readable test results in JSON format.

```json
{
  "timestamp": "2026-03-12T14:00:00Z",
  "sprint": "sprint-1",
  "duration_ms": 4231,
  "summary": {
    "total": 28,
    "passed": 28,
    "failed": 0,
    "skipped": 0
  },
  "coverage": {
    "statements": 87.5,
    "branches": 82.3,
    "functions": 91.2,
    "lines": 86.8
  },
  "suites": [
    {
      "name": "firestore-schema.test.js",
      "tests": 15,
      "passed": 15,
      "failed": 0,
      "duration_ms": 2134
    },
    {
      "name": "api-health.test.js",
      "tests": 5,
      "passed": 5,
      "failed": 0,
      "duration_ms": 358
    },
    {
      "name": "auth-tokens.test.js",
      "tests": 8,
      "passed": 8,
      "failed": 0,
      "duration_ms": 1739
    },
    {
      "name": "sprint-crud.test.js",
      "tests": 10,
      "passed": 10,
      "failed": 0,
      "duration_ms": 1850
    }
  ]
}
```

### 2. coverage-report.html
Interactive HTML coverage report showing:
- Line-by-line coverage
- Uncovered branches
- Function coverage
- File-by-file breakdown

Open with: `open artifacts/coverage-report.html`

### 3. firestore-schema-export.json
Complete Firestore schema for review:
```json
{
  "collections": [
    {
      "name": "sprints",
      "fields": {
        "title": "string (max 100)",
        "welcome_message": "string (max 500)",
        "starts_at": "timestamp",
        "ends_at": "timestamp",
        "support_budget": "number (1-10, default 5)",
        "email_verification_required": "boolean (default false)",
        "admin_token_hash": "string",
        "is_archived": "boolean (default false)",
        "created_at": "timestamp",
        "updated_at": "timestamp"
      },
      "subcollections": [
        "participants",
        "topics",
        "reports",
        "fingerprint_logs"
      ]
    }
  ]
}
```

### 4. security-rules.txt
Firestore security rules configuration:
```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /sprints/{sprintId} {
      allow read: if true;
      allow write: if request.auth != null;
      // ... (complete rules)
    }
  }
}
```

### 4. test-log.txt
Detailed execution log with timestamps:
```
[2026-03-12 14:00:00] Starting Sprint 1 UAT
[2026-03-12 14:00:01] Cleaning test database
[2026-03-12 14:00:02] Running migrations
[2026-03-12 14:00:03] Migration 001_create_sprints_table.sql - OK
[2026-03-12 14:00:03] Migration 002_create_participants_table.sql - OK
[2026-03-12 14:00:04] Migration 003_create_topics_table.sql - OK
[2026-03-12 14:00:04] All migrations completed
[2026-03-12 14:00:05] Running test suite: database-schema.test.js
[2026-03-12 14:00:05] ✓ Sprint table exists
[2026-03-12 14:00:05] ✓ Sprint table has id column (UUID, primary key)
...
```

## Success Criteria

UAT passes if:
- ✅ All 28 tests pass
- ✅ Code coverage ≥ 80%
- ✅ No errors in test execution
- ✅ Database schema matches specification
- ✅ All artifacts generated successfully

## Troubleshooting

### Firestore Emulator Not Running
```
Error: connect ECONNREFUSED 127.0.0.1:8080
```

**Solution:**
1. Start Firestore emulator: `gcloud emulators firestore start --host-port=localhost:8080`
2. Check emulator status: `ps aux | grep firestore`
3. Verify FIRESTORE_EMULATOR_HOST env var is set

### Backend API Not Responding
```
Error: API health check failed
```

**Solution:**
1. Check backend is running: `ps aux | grep uvicorn`
2. Start backend: `cd src/backend && uvicorn main:app --port 8080 --reload`
3. Verify API_PORT in `.env.test` matches backend port

### Test Failures
```
Expected collection "sprints" to exist
```

**Solution:**
1. Verify Firestore emulator is running
2. Check Firestore schema in `docs/specs/FIRESTORE_DATA_MODEL.md`
3. Ensure backend creates collections on first write
4. Review test setup and teardown

### Coverage Below Threshold
```
Coverage: 75% (below minimum 80%)
```

**Solution:**
1. Review uncovered lines in coverage report
2. Add tests for uncovered code paths
3. Remove dead code if applicable

## UAT Session Checklist

### Pre-Session
- [ ] Test environment set up
- [ ] Database clean and migrated
- [ ] All dependencies installed
- [ ] `.env.test` configured

### During Session
- [ ] Demonstrate test execution live
- [ ] Show test output and logs
- [ ] Review coverage report
- [ ] Inspect database schema dump
- [ ] Walk through each acceptance criterion

### Post-Session
- [ ] All acceptance criteria met
- [ ] Artifacts archived
- [ ] Issues documented (if any)
- [ ] Sign-off received

## Next Steps

After Sprint 1 UAT passes:
1. Archive artifacts to `artifacts/YYYY-MM-DD-HHMMSS/`
2. Deploy Firestore security rules to staging
3. Deploy composite indexes to staging
4. Tag repository: `git tag sprint-1-uat-passed`
5. Update project board
6. Begin Sprint 2 development
7. Schedule Sprint 2 UAT session

## Contact

For questions or issues with this UAT:
- Review `docs/TESTING_STRATEGY.md`
- Check `docs/ROADMAP.md` for sprint context
- Consult `docs/weighin_sprint_functional_spec.md` for requirements
