# Sprint 1 - User Acceptance Test Checklist

## Overview
Sprint 1 delivers the foundational database, authentication, and sprint CRUD functionality.

## Acceptance Criteria

### Database & Infrastructure
- [ ] Firestore database configured and accessible
- [ ] Security rules implemented and enforced
- [ ] Composite indexes created for efficient queries
- [ ] Collections structure matches data model

### API Health
- [ ] `/health` endpoint returns 200 with status "ok"
- [ ] `/api/v1/status` endpoint returns system information
- [ ] Invalid routes return 404
- [ ] Error responses follow consistent format

### Authentication
- [ ] Admin token generation creates 256-bit secure token
- [ ] Admin token is hashed with bcrypt
- [ ] Admin token validation works correctly
- [ ] Invalid admin tokens are rejected
- [ ] Session token generation creates valid JWT
- [ ] Session token validation works correctly
- [ ] Tampered session tokens are rejected
- [ ] Expired session tokens are rejected

### Sprint CRUD
- [ ] Sprint creation with valid data succeeds
- [ ] Sprint document is stored in Firestore
- [ ] Required field validation works
- [ ] Date constraint validation works (end after start)
- [ ] Sprint retrieval by ID works (public access)
- [ ] Admin token hash is not exposed in public view
- [ ] Non-existent sprint returns 404
- [ ] Sprint update with valid admin token succeeds
- [ ] Sprint update without admin token is rejected
- [ ] Sprint update with invalid admin token is rejected
- [ ] Sprint archival with admin token succeeds
- [ ] Archived sprint is marked correctly in Firestore

## Test Execution

### Prerequisites
1. Staging environment deployed
2. Firestore database accessible
3. Environment variables configured

### Run Tests
```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
cd tests/staging
./run_staging_tests.sh backend
```

### Expected Results
- All backend tests pass (100%)
- No errors in logs
- Database operations complete successfully

## Sign-off

- [ ] All acceptance criteria met
- [ ] Tests executed successfully
- [ ] No critical issues found
- [ ] Ready for Sprint 2

**Tested by**: _________________  
**Date**: _________________  
**Signature**: _________________
