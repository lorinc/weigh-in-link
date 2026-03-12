# Weigh-In Sprint — Development Roadmap

## Overview

This roadmap organizes development into 6 sprints, each ending with a **User Acceptance Test (UAT)** session where you can see:
- Actual test execution (not just "Done")
- Test logs and output
- Pass/fail results with evidence
- Screenshots/recordings where applicable

**Key Principle:** Testing code is completely separate from system code.

## Project Structure

```
weighin.link/
├── src/                    # System code (application)
│   ├── frontend/
│   ├── backend/
│   └── shared/
├── tests/                  # Testing code (completely separate)
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── uat/
├── docs/
└── infrastructure/
```

## Sprint Overview

| Sprint | Duration | Focus Area | UAT Deliverable |
|--------|----------|------------|-----------------|
| Sprint 1 | 2 weeks | Foundation & Database | Database schema tests + API scaffolding tests |
| Sprint 2 | 2 weeks | Sprint Creation & Admin | End-to-end sprint creation flow with admin access |
| Sprint 3 | 2 weeks | Participant Flow & Topics | Complete participant journey from browse to topic creation |
| Sprint 4 | 2 weeks | Support System & Notes | Support allocation, movement, and note functionality |
| Sprint 5 | 2 weeks | Moderation & LLM Integration | Reporting, duplicate detection, and conduct enforcement |
| Sprint 6 | 2 weeks | Production Hardening | Load testing, security scanning, DR verification |

---

## Sprint 1: Foundation & Database
**Duration:** 2 weeks  
**Goal:** Establish database schema and API foundation

**Note:** Infrastructure setup (GCP, Cloud Run, Firestore, CI/CD) was completed in Sprint 0.

### Deliverables
1. Firestore schema implementation (collections and subcollections)
2. API scaffolding (Python FastAPI)
3. Authentication middleware (admin tokens, session tokens)
4. Basic CRUD endpoints for sprints
5. Health check endpoints (already deployed)

### UAT Criteria
- [x] Firestore database configured (completed in Sprint 0)
- [x] API health endpoint returns 200 (completed in Sprint 0)
- [ ] Firestore collections and subcollections created with correct schema
- [ ] Firestore security rules implemented
- [ ] Composite indexes configured
- [ ] Admin token generation and validation works
- [ ] Session token generation and validation works
- [ ] Sprint CRUD endpoints functional

### UAT Execution
**Location:** `tests/uat/sprint-1/`

**Test Files:**
- `firestore-schema.test.js` - Validates Firestore collections, subcollections, and document structure
- `api-health.test.js` - Tests API availability and basic responses
- `auth-tokens.test.js` - Tests token generation and validation
- `sprint-crud.test.js` - Tests sprint creation, retrieval, update endpoints

**How to Run:**
```bash
cd tests/uat/sprint-1
./run-all.sh
```

**Expected Output:**
```
✓ Firestore schema validation (15 tests)
  ✓ Sprint collection exists with correct structure
  ✓ Participants subcollection has required fields
  ✓ Topics subcollection has correct constraints
  ✓ Support allocations subcollection structure validated
  ✓ Reports subcollection structure validated
  ✓ Fingerprint logs subcollection structure validated
  ...

✓ API health checks (5 tests)
  ✓ GET /health returns 200
  ✓ GET /health returns correct format
  ...

✓ Authentication (8 tests)
  ✓ Admin token generates 256-bit entropy
  ✓ Admin token validates correctly
  ✓ Session token includes participant ID
  ...

✓ Sprint CRUD operations (10 tests)
  ✓ Can create sprint with valid data
  ✓ Sprint document stored in Firestore
  ✓ Can retrieve sprint by ID
  ✓ Admin token required for updates
  ...

Test Suites: 4 passed, 4 total
Tests:       38 passed, 38 total
Time:        5.142s
```

**Artifacts:**
- `test-results.json` - Machine-readable results
- `coverage-report.html` - Code coverage report
- `firestore-schema-export.json` - Actual Firestore schema for review
- `security-rules.txt` - Firestore security rules configuration

---

## Sprint 2: Sprint Creation & Admin
**Duration:** 2 weeks  
**Goal:** Complete sprint creation flow and admin dashboard

### Deliverables
1. Sprint creation API endpoint
2. Sprint creation form (frontend)
3. Admin token generation and secure storage
4. Admin URL generation
5. Admin dashboard (view sprint, basic stats)
6. Sprint editing (before start date)

### UAT Criteria
- [ ] User can create sprint via UI
- [ ] Admin URL is generated and accessible
- [ ] Admin can view sprint details
- [ ] Admin can edit sprint before start date
- [ ] Admin cannot edit sprint after start date
- [ ] Sprint state transitions correctly (scheduled → active → closed)

### UAT Execution
**Location:** `tests/uat/sprint-2/`

**Test Files:**
- `sprint-creation.e2e.test.js` - End-to-end sprint creation
- `admin-access.e2e.test.js` - Admin authentication and access
- `sprint-lifecycle.test.js` - State transitions

**How to Run:**
```bash
cd tests/uat/sprint-2
npm run test:e2e -- --headed --video
```

**Expected Output:**
```
Running: sprint-creation.e2e.test.js

✓ Sprint Creation Flow (12 tests)
  ✓ Loads sprint creation form
  ✓ Validates required fields
  ✓ Accepts valid sprint data
  ✓ Generates admin URL
  ✓ Displays shareable URL
  ✓ Copies URLs to clipboard
  ...

✓ Admin Access (8 tests)
  ✓ Admin URL authenticates correctly
  ✓ Invalid admin token returns 403
  ✓ Admin sees sprint dashboard
  ...

✓ Sprint Lifecycle (6 tests)
  ✓ New sprint is in 'scheduled' state
  ✓ Sprint transitions to 'active' at start time
  ✓ Sprint transitions to 'closed' at end time
  ...

Test Suites: 3 passed, 3 total
Tests:       26 passed, 26 total
Time:        18.442s

Videos saved to: tests/uat/sprint-2/videos/
Screenshots saved to: tests/uat/sprint-2/screenshots/
```

**Artifacts:**
- `test-results.json`
- `videos/sprint-creation-flow.mp4` - Screen recording of test
- `screenshots/` - Screenshots at each step
- `test-log.txt` - Detailed execution log

---

## Sprint 3: Participant Flow & Topics
**Duration:** 2 weeks  
**Goal:** Participant identification, pseudonyms, and topic creation

### Deliverables
1. Participant identification flow (name + optional email)
2. Email verification system (if enabled)
3. Browser fingerprinting implementation
4. Pseudonym generation (adjective + animal)
5. Topic creation form with character counter
6. Topic display and listing
7. Topic search functionality

### UAT Criteria
- [ ] Visitor can browse topics without identifying
- [ ] First action triggers identification modal
- [ ] Email verification sends code and validates
- [ ] Pseudonym is generated and displayed
- [ ] Participant can create topic (200-500 chars)
- [ ] Character counter shows correct labels
- [ ] Topic appears in list immediately
- [ ] Fingerprint prevents duplicate participation

### UAT Execution
**Location:** `tests/uat/sprint-3/`

**Test Files:**
- `participant-identification.e2e.test.js`
- `email-verification.test.js`
- `fingerprinting.test.js`
- `topic-creation.e2e.test.js`
- `pseudonym-generation.test.js`

**How to Run:**
```bash
cd tests/uat/sprint-3
npm run test:e2e -- --headed
npm run test:integration
```

**Expected Output:**
```
✓ Participant Identification (15 tests)
  ✓ Browse mode allows viewing without ID
  ✓ Support button triggers ID modal
  ✓ Name validation works correctly
  ✓ Email validation (when required)
  ✓ Pseudonym assigned after ID
  ...

✓ Email Verification (7 tests)
  ✓ Verification code sent to email
  ✓ Code validates within 15 minutes
  ✓ Invalid code rejected
  ✓ Expired code rejected
  ...

✓ Browser Fingerprinting (10 tests)
  ✓ Fingerprint captured on first ID
  ✓ Same fingerprint returns same participant
  ✓ Different fingerprint creates new participant
  ✓ Duplicate attempt logged
  ...

✓ Topic Creation (18 tests)
  ✓ Character counter updates in real-time
  ✓ < 200 chars shows "Write more please"
  ✓ 200-299 shows "Short, but okay"
  ✓ 300-400 shows "Perfect"
  ✓ > 500 blocks input
  ✓ Topic saves to database
  ✓ Topic appears in list
  ...

Test Suites: 5 passed, 5 total
Tests:       50 passed, 50 total
Time:        32.156s
```

**Artifacts:**
- `test-results.json`
- `email-verification-logs.txt` - Email sending logs
- `fingerprint-samples.json` - Sample fingerprints captured
- `videos/participant-flow.mp4`

---

## Sprint 4: Support System & Notes
**Duration:** 2 weeks  
**Goal:** Support allocation, movement, and participant notes

### Deliverables
1. Support allocation system (budget per participant)
2. Support add/remove functionality
3. Support movement between topics
4. Per-topic cap enforcement (max 2)
5. Participant note creation and editing
6. Creator note functionality
7. Participant dashboard (supports remaining, my topics)

### UAT Criteria
- [ ] Participant receives correct support budget
- [ ] Can add 1-2 supports to a topic
- [ ] Cannot exceed budget
- [ ] Cannot add more than 2 supports per topic
- [ ] Can move supports between topics
- [ ] Support count updates in real-time
- [ ] Can add one note per topic
- [ ] Can edit own note
- [ ] Creator can add creator notes

### UAT Execution
**Location:** `tests/uat/sprint-4/`

**Test Files:**
- `support-allocation.e2e.test.js`
- `support-movement.test.js`
- `support-constraints.test.js`
- `participant-notes.e2e.test.js`
- `creator-notes.test.js`

**How to Run:**
```bash
cd tests/uat/sprint-4
npm run test:e2e
npm run test:integration
```

**Expected Output:**
```
✓ Support Allocation (20 tests)
  ✓ Participant receives budget (default 5)
  ✓ Can add 1 support to topic
  ✓ Can add 2 supports to topic
  ✓ Cannot add 3 supports to same topic
  ✓ Budget decreases correctly
  ✓ Cannot exceed total budget
  ✓ Support count updates on topic
  ...

✓ Support Movement (12 tests)
  ✓ Can remove support from topic
  ✓ Budget increases when removed
  ✓ Can move support to different topic
  ✓ Atomic move operation works
  ✓ Topic counts update correctly
  ...

✓ Participant Notes (15 tests)
  ✓ Can add note to topic (max 300 chars)
  ✓ Note displays with pseudonym
  ✓ Can edit own note
  ✓ Cannot edit others' notes
  ✓ Edit indicator appears
  ✓ One note per participant per topic enforced
  ...

✓ Creator Notes (8 tests)
  ✓ Creator can add note to any topic
  ✓ Note displays as "Sprint Creator"
  ✓ Visually distinct from participant notes
  ✓ Can edit creator note anytime
  ...

Test Suites: 5 passed, 5 total
Tests:       55 passed, 55 total
Time:        28.891s
```

**Artifacts:**
- `test-results.json`
- `support-state-transitions.log` - State changes during tests
- `videos/support-movement.mp4`
- `screenshots/participant-dashboard.png`

---

## Sprint 5: Moderation & LLM Integration
**Duration:** 2 weeks  
**Goal:** Reporting, duplicate detection, and conduct enforcement

### Deliverables
1. Reporting system (topics and notes)
2. Admin moderation panel
3. Content removal with tombstones
4. Identity reveal functionality
5. Vertex AI integration (Gemini)
6. Duplicate topic detection
7. Topic self-flagging as duplicate
8. Topic archival by creator

### UAT Criteria
- [ ] Participant can report topic/note
- [ ] Creator sees reports in admin panel
- [ ] Creator can remove content (tombstone appears)
- [ ] Creator can reveal participant identity
- [ ] Duplicate detection suggests similar topics
- [ ] Topic creator can flag own topic as duplicate
- [ ] Creator can archive topics (supports returned)
- [ ] LLM API calls are logged and monitored

### UAT Execution
**Location:** `tests/uat/sprint-5/`

**Test Files:**
- `reporting-system.e2e.test.js`
- `moderation.e2e.test.js`
- `duplicate-detection.test.js`
- `llm-integration.test.js`
- `topic-archival.test.js`

**How to Run:**
```bash
cd tests/uat/sprint-5
npm run test:e2e
npm run test:integration
npm run test:llm -- --mock  # Uses mock LLM for testing
```

**Expected Output:**
```
✓ Reporting System (12 tests)
  ✓ Report button appears for participants
  ✓ Can report topic with reason
  ✓ Can report note with reason
  ✓ Report appears in admin panel
  ✓ Report includes reporter pseudonym
  ...

✓ Moderation (15 tests)
  ✓ Creator can remove topic
  ✓ Tombstone appears for removed topic
  ✓ Supports returned when topic removed
  ✓ Creator can remove note
  ✓ Creator can reveal identity
  ✓ Identity reveal shows name, email, fingerprint
  ...

✓ Duplicate Detection (18 tests)
  ✓ LLM analyzes new topic text
  ✓ Returns similar existing topics
  ✓ Shows similarity scores
  ✓ Participant can choose to proceed
  ✓ Participant can support existing instead
  ✓ Caches embeddings for performance
  ...

✓ Topic Self-Flagging (10 tests)
  ✓ Topic creator can flag own topic
  ✓ Can select target topic
  ✓ Can add explanation (max 100 chars)
  ✓ Duplicate badge appears
  ✓ Link to related topic works
  ✓ Cannot create circular references
  ...

✓ Topic Archival (8 tests)
  ✓ Creator can archive topic
  ✓ Supports returned to participants
  ✓ Archive label appears
  ✓ Historical support count preserved
  ...

Test Suites: 5 passed, 5 total
Tests:       63 passed, 63 total
Time:        41.223s

LLM API Calls: 45 (all mocked)
Estimated Cost: $0.00 (mock mode)
```

**Artifacts:**
- `test-results.json`
- `llm-api-calls.log` - All LLM requests/responses
- `duplicate-detection-samples.json` - Sample similarity results
- `videos/moderation-flow.mp4`
- `identity-reveal-audit.log` - Audit trail

---

## Sprint 6: Production Hardening
**Duration:** 2 weeks  
**Goal:** Security, performance, monitoring, and disaster recovery

### Deliverables
1. Cloud Armor WAF configuration
2. Rate limiting implementation
3. Load testing and performance optimization
4. Cloud Monitoring dashboards
5. Alerting rules
6. Disaster recovery setup (cross-region replica)
7. Backup and restore procedures
8. Security scanning and vulnerability fixes

### UAT Criteria
- [ ] WAF blocks malicious requests
- [ ] Rate limiting prevents abuse
- [ ] System handles 1000 concurrent users
- [ ] API latency p95 < 500ms
- [ ] Monitoring dashboards show all metrics
- [ ] Alerts trigger correctly
- [ ] Database backup/restore works
- [ ] Failover to DR region succeeds
- [ ] No critical security vulnerabilities

### UAT Execution
**Location:** `tests/uat/sprint-6/`

**Test Files:**
- `load-testing.js` (Artillery/k6)
- `security-scan.test.js`
- `rate-limiting.test.js`
- `monitoring.test.js`
- `disaster-recovery.test.js`

**How to Run:**
```bash
cd tests/uat/sprint-6

# Load testing
npm run test:load -- --duration 300s --users 1000

# Security scanning
npm run test:security

# DR testing
npm run test:dr
```

**Expected Output:**
```
✓ Load Testing (Artillery)
  Scenario: Normal usage
  Duration: 300s
  Virtual users: 1000
  
  Requests: 45,234 total
  Success rate: 99.8%
  
  Latency:
    p50: 120ms
    p95: 380ms
    p99: 620ms
  
  Errors: 89 (0.2%)
    - 503 Service Unavailable: 45
    - Timeout: 44

✓ Security Scanning (20 tests)
  ✓ No SQL injection vulnerabilities
  ✓ XSS protection enabled
  ✓ CSRF tokens validated
  ✓ TLS 1.3 enforced
  ✓ Security headers present
  ✓ No exposed secrets in code
  ✓ Dependencies have no critical CVEs
  ...

✓ Rate Limiting (8 tests)
  ✓ Topic creation limited to 3/24h
  ✓ Note creation limited to 10/24h
  ✓ Support moves limited to 20/24h
  ✓ IP-based rate limiting works
  ✓ 429 response returned when exceeded
  ...

✓ Monitoring (12 tests)
  ✓ Metrics exported to Cloud Monitoring
  ✓ Dashboard displays all key metrics
  ✓ Uptime checks running
  ✓ Error reporting captures exceptions
  ✓ Logs aggregated correctly
  ...

✓ Disaster Recovery (6 tests)
  ✓ Database backup completes successfully
  ✓ Backup restore verified
  ✓ Cross-region replica synced
  ✓ Failover to DR region (RTO: 18 minutes)
  ✓ Application functional in DR region
  ✓ Failback to primary region works
  ...

Test Suites: 5 passed, 5 total
Tests:       46 passed, 46 total
Time:        8m 42s
```

**Artifacts:**
- `load-test-report.html` - Detailed performance metrics
- `security-scan-report.pdf` - Vulnerability assessment
- `monitoring-dashboard.png` - Screenshot of dashboards
- `dr-failover-log.txt` - Complete DR test log
- `performance-baseline.json` - Performance benchmarks

---

## UAT Session Format

Each sprint ends with a **live UAT session** where you:

1. **Review the test plan** - What will be tested and why
2. **Watch tests execute** - See actual test runs, not just results
3. **Review logs and output** - Examine detailed execution logs
4. **Inspect artifacts** - View screenshots, videos, reports
5. **Verify acceptance criteria** - Confirm all criteria met
6. **Sign off or request fixes** - Approve sprint or identify issues

### UAT Session Checklist

```markdown
## Sprint X UAT Session - [Date]

### Pre-Session
- [ ] All tests passing in CI/CD
- [ ] Test artifacts generated
- [ ] UAT environment deployed
- [ ] Test data prepared

### During Session
- [ ] Demonstrate test execution live
- [ ] Show test logs and output
- [ ] Review all artifacts
- [ ] Walk through acceptance criteria
- [ ] Answer questions

### Post-Session
- [ ] Document any issues found
- [ ] Update test cases if needed
- [ ] Sign-off received (or fixes scheduled)
- [ ] Artifacts archived
```

---

## Testing Strategy

See `docs/TESTING_STRATEGY.md` for complete details on:
- Test organization and structure
- Unit vs integration vs E2E testing
- Test data management
- CI/CD integration
- Coverage requirements

---

## Success Metrics

Each sprint UAT must achieve:
- **Test pass rate:** ≥ 95%
- **Code coverage:** ≥ 80% for new code
- **Performance:** All endpoints < 1s response time
- **Security:** No critical or high vulnerabilities
- **Documentation:** All features documented

---

## Next Steps

1. Review this roadmap
2. Confirm sprint priorities and timelines
3. Set up test infrastructure (see `docs/TESTING_STRATEGY.md`)
4. Begin Sprint 1 development
5. Schedule Sprint 1 UAT session

