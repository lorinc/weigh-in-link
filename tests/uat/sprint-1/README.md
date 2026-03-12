# Sprint 1 UAT - Foundation & Database

## Purpose

Validate that the foundation infrastructure and database schema are correctly implemented and meet all acceptance criteria.

## Acceptance Criteria

- [ ] Database migrations run successfully
- [ ] All tables created with correct schema
- [ ] Foreign key constraints validated
- [ ] API health endpoint returns 200
- [ ] Admin token generation and validation works
- [ ] Session token generation and validation works

## Prerequisites

### Environment
- PostgreSQL 15+ running locally or via Cloud SQL emulator
- Node.js 18+
- npm or yarn installed

### Environment Variables
Create `.env.test` file:
```bash
DATABASE_URL=postgresql://test:test@localhost:5432/weighin_test
NODE_ENV=test
API_PORT=3001
```

### Setup
```bash
# Install dependencies
npm install

# Run database migrations
npm run db:migrate:test

# Seed test data (optional)
npm run db:seed:test
```

## Test Files

### 1. database-schema.test.js
**Purpose:** Validates database schema matches specification  
**Tests:** 15  
**Duration:** ~2s

Validates:
- All tables exist
- Column types and constraints
- Foreign key relationships
- Indexes
- Default values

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
- Admin token hashing
- Admin token validation
- Session token generation
- Session token validation
- Token expiration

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
# Database schema tests
npm test -- database-schema.test.js --verbose

# API health tests
npm test -- api-health.test.js --verbose

# Auth token tests
npm test -- auth-tokens.test.js --verbose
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

Running database migrations...
✓ Migrations completed successfully

Running test suites...

 PASS  ./database-schema.test.js
  Database Schema Validation
    Sprint Table
      ✓ table exists (45ms)
      ✓ has id column (UUID, primary key) (12ms)
      ✓ has title column (VARCHAR(100), NOT NULL) (8ms)
      ✓ has welcome_message column (VARCHAR(500), NOT NULL) (7ms)
      ✓ has starts_at column (TIMESTAMP, NOT NULL) (6ms)
      ✓ has ends_at column (TIMESTAMP, NOT NULL) (6ms)
      ✓ has support_budget column (INTEGER, DEFAULT 5) (7ms)
      ✓ has admin_token_hash column (VARCHAR(255), NOT NULL) (6ms)
    Participant Table
      ✓ table exists (8ms)
      ✓ has foreign key to Sprint (10ms)
      ✓ has unique constraint on (sprint_id, fingerprint_hash) (9ms)
    Topic Table
      ✓ table exists (7ms)
      ✓ has check constraint on body length (200-500) (11ms)
    Support Allocation Table
      ✓ table exists (6ms)
      ✓ has unique constraint on (participant_id, topic_id) (8ms)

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

Test Suites: 3 passed, 3 total
Tests:       28 passed, 28 total
Snapshots:   0 total
Time:        4.231s

Coverage:
  Statements   : 87.5% ( 210/240 )
  Branches     : 82.3% ( 51/62 )
  Functions    : 91.2% ( 31/34 )
  Lines        : 86.8% ( 198/228 )

Generating artifacts...
✓ test-results.json created
✓ coverage-report.html created
✓ database-schema-dump.sql created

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
      "name": "database-schema.test.js",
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

### 3. database-schema-dump.sql
Complete database schema for review:
```sql
-- Sprint 1 Database Schema Dump
-- Generated: 2026-03-12 14:00:00

CREATE TABLE sprints (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(100) NOT NULL,
    welcome_message VARCHAR(500) NOT NULL,
    starts_at TIMESTAMP NOT NULL,
    ends_at TIMESTAMP NOT NULL,
    support_budget INTEGER NOT NULL DEFAULT 5,
    email_verification_required BOOLEAN NOT NULL DEFAULT false,
    admin_token_hash VARCHAR(255) NOT NULL,
    is_archived BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT valid_dates CHECK (ends_at > starts_at),
    CONSTRAINT valid_budget CHECK (support_budget >= 1 AND support_budget <= 10)
);

-- ... (complete schema)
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

### Database Connection Failed
```
Error: connect ECONNREFUSED 127.0.0.1:5432
```

**Solution:**
1. Ensure PostgreSQL is running: `pg_ctl status`
2. Check connection string in `.env.test`
3. Verify database exists: `createdb weighin_test`

### Migration Errors
```
Error: relation "sprints" already exists
```

**Solution:**
1. Drop test database: `dropdb weighin_test`
2. Recreate: `createdb weighin_test`
3. Run migrations again: `npm run db:migrate:test`

### Test Failures
```
Expected table "sprints" to exist
```

**Solution:**
1. Check migration files in `src/backend/migrations/`
2. Verify migration order
3. Check for SQL syntax errors
4. Review migration logs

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
2. Tag repository: `git tag sprint-1-uat-passed`
3. Update project board
4. Begin Sprint 2 development
5. Schedule Sprint 2 UAT session

## Contact

For questions or issues with this UAT:
- Review `docs/TESTING_STRATEGY.md`
- Check `docs/ROADMAP.md` for sprint context
- Consult `docs/weighin_sprint_functional_spec.md` for requirements
