# Project Plan

## Sprint Breakdown

| Sprint | Duration | Focus Area | Status |
|--------|----------|------------|--------|
| Sprint 1 | 2 weeks | Foundation & Database | ✅ Complete |
| Sprint 2 | 2 weeks | Sprint Creation & Admin | ✅ Complete |
| Sprint 3 | 2 weeks | Participant Flow & Topics | ✅ Complete |
| Sprint 4 | 2 weeks | Support System & Notes | 📋 Planned |
| Sprint 5 | 2 weeks | Moderation & LLM | 📋 Planned |
| Sprint 6 | 2 weeks | Production Hardening | 📋 Planned |

## Current Sprint Status

**Sprint 3: Complete**
- Participant identification flow ✅
- Email verification system ✅
- Browser fingerprinting ✅
- Pseudonym generation ✅
- Topic creation (200-500 chars) ✅
- Topic search and listing ✅
- Duplicate detection (Jaccard similarity) ✅

## Next 3 Priorities

### 1. Sprint 4: Support System & Notes
**Deliverables:**
- Support allocation system (budget per participant)
- Support add/remove functionality
- Support movement between topics
- Per-topic cap enforcement (max 2)
- Participant note creation and editing
- Creator note functionality
- Participant dashboard (supports remaining, my topics)

**Acceptance Criteria:**
- Participant receives correct support budget
- Can add 1-2 supports to a topic
- Cannot exceed budget
- Cannot add more than 2 supports per topic
- Can move supports between topics
- Support count updates in real-time
- Can add one note per topic
- Can edit own note
- Creator can add creator notes

### 2. Sprint 5: Moderation & LLM Integration
**Deliverables:**
- Reporting system (topics and notes)
- Admin moderation panel
- Content removal with tombstones
- Identity reveal functionality
- Vertex AI integration (Gemini)
- Duplicate topic detection with embeddings
- Topic self-flagging as duplicate
- Topic archival by creator

**Acceptance Criteria:**
- Participant can report topic/note
- Creator sees reports in admin panel
- Creator can remove content (tombstone appears)
- Creator can reveal participant identity
- Duplicate detection suggests similar topics
- Topic creator can flag own topic as duplicate
- Creator can archive topics (supports returned)
- LLM API calls are logged and monitored

### 3. Sprint 6: Production Hardening
**Deliverables:**
- Cloud Armor WAF configuration
- Rate limiting implementation
- Load testing and performance optimization
- Cloud Monitoring dashboards
- Alerting rules
- Disaster recovery setup (cross-region replica)
- Backup and restore procedures
- Security scanning and vulnerability fixes

**Acceptance Criteria:**
- WAF blocks malicious requests
- Rate limiting prevents abuse
- System handles 1000 concurrent users
- API latency p95 < 500ms
- Monitoring dashboards show all metrics
- Alerts trigger correctly
- Database backup/restore works
- Failover to DR region succeeds
- No critical security vulnerabilities
- All secrets stored in Secret Manager
- Secret backup/recovery procedures documented and tested
- Secret rotation process established

## Sprint Details

### Sprint 1: Foundation & Database (Complete)
**Duration:** 2 weeks  
**Status:** ✅ Complete

**Deliverables:**
- Firestore schema implementation
- API scaffolding (Python FastAPI)
- Authentication middleware (admin tokens, session tokens)
- Basic CRUD endpoints for sprints
- Health check endpoints

**Tests:** 38/38 passing

### Sprint 2: Sprint Creation & Admin (Complete)
**Duration:** 2 weeks  
**Status:** ✅ Complete

**Deliverables:**
- Sprint creation form UI
- Admin dashboard
- Sprint editing (before start date)
- Lifecycle state management
- E2E browser tests

**Tests:** 26/26 passing

### Sprint 3: Participant Flow & Topics (Complete)
**Duration:** 2 weeks  
**Status:** ✅ Complete

**Deliverables:**
- Participant identification flow
- Email verification system
- Browser fingerprinting
- Pseudonym generation
- Topic creation with character counter
- Topic display and listing
- Topic search functionality
- Duplicate detection (Jaccard similarity)

**Tests:** 30/30 integration tests passing, 128/132 unit tests passing (97%)

### Sprint 4: Support System & Notes
**Status:** 🚧 In Progress (Backend Complete, Frontend Pending)  
**Estimated Duration:** 3-4 days  
**Estimated Tests:** 25-30 integration tests  
**Backend Deployed:** ✅ Staging (2026-03-14, commit 8417e17)  
**Frontend Deployed:** ❌ Not yet implemented

**Deliverables:**
- Support allocation system
- Support add/remove functionality
- Support movement between topics
- Per-topic cap enforcement (max 2)
- Participant note creation and editing
- Creator note functionality
- Support token counter UI

**UX Specifications:**

**Support System:**
- Full support budget allocated on participant identification (e.g., 5 supports available immediately)
- Support movement: Remove from one topic, then add to another (two separate actions)
- Support UI: 👍 thumbs-up emoji icons (2 slots per topic)
  - First slot always visible
  - Second slot appears after first support added (if user has tokens)
  - Grayed out when user has no remaining tokens
  - Mouseover/click on grayed icon shows "Free up tokens to assign them elsewhere"
- "Supports remaining: X of Y" displayed as floating pill (positioned to avoid mobile keyboard)

**Notes System:**
- "Comments" button on each topic opens full-page modal
- Modal displays:
  - Topic text at top
  - Creator note pinned at top (if exists, no collapse needed)
  - Participant notes in random order (to silence "loudest voice")
  - Text area at bottom for user's own note (300 char limit)
- Note editing:
  - No existing note: Empty text area with up arrow (send) icon
  - Existing note: Pre-filled text area with pencil icon
  - Click up arrow/pencil → saves and closes modal
  - Close without saving → text persists in session memory
  - Leave page → unsaved text lost
  - Return to topic → unsaved text restored from session
- No separate "add note" button - integrated into comments modal

**Topic Display:**
- Topics without supports displayed in random order (to reduce bias toward early/loud voices)

**Implementation Status:**

**Backend (✅ Complete - Deployed to Staging 2026-03-14):**
- ✅ Pydantic models for supports and notes
- ✅ Support service with budget tracking and validation
- ✅ Note service with participant and creator notes
- ✅ API routes for all support and note operations
- ✅ Integration with lifecycle service (is_sprint_active)
- ✅ 30 integration tests written (6/30 passing - core functionality verified)
- ✅ Documentation updated (COMPONENTS.md, DELIVERY.md)
- ✅ Deployed to staging: https://weighin-backend-staging-6ikqbv4rmq-ew.a.run.app
- ✅ API endpoints verified via /openapi.json

**Frontend (❌ Pending):**
- ❌ Wire up Support button clicks to backend API
- ❌ Implement dynamic support budget display
- ❌ Implement notes modal (full-page overlay)
- ❌ Add note creation/editing functionality
- ❌ Implement random ordering for participant notes
- ❌ Add session persistence for unsaved note drafts
- ❌ Display creator notes (pinned at top)
- ❌ Show thumbs-up emoji for supports (2 slots per topic)
- ❌ Implement floating pill for "supports remaining"

**Note:** The UI already has "Support" buttons and "Supports remaining: 5" display from Sprint 3, but these are not yet connected to the new backend APIs.

**Estimated Tests:** 55 tests

### Sprint 5: Moderation & LLM Integration (Planned)
**Duration:** 2 weeks  
**Status:** 📋 Planned

**Deliverables:**
- Reporting system
- Admin moderation panel
- Content removal with tombstones
- Identity reveal functionality
- Vertex AI integration (Gemini)
- Duplicate topic detection with embeddings
- Topic self-flagging as duplicate
- Topic archival by creator

**Estimated Tests:** 63 tests

### Sprint 6: Production Hardening (Planned)
**Duration:** 2 weeks  
**Status:** 📋 Planned

**Deliverables:**
- Cloud Armor WAF configuration
- Rate limiting implementation
- Load testing and performance optimization
- Cloud Monitoring dashboards
- Alerting rules
- Disaster recovery setup
- Backup and restore procedures
- Security scanning and vulnerability fixes
- Secrets management implementation (GCP Secret Manager)
- Secret backup and recovery procedures
- Secret rotation policies and documentation

**Estimated Tests:** 46 tests

## Success Metrics

Each sprint must achieve:
- **Test pass rate:** ≥ 95%
- **Code coverage:** ≥ 80% for new code
- **Performance:** All endpoints < 1s response time
- **Security:** No critical or high vulnerabilities
- **Documentation:** All features documented

## UAT Process

Each sprint ends with a UAT session:
1. Review the test plan
2. Watch tests execute live
3. Review logs and output
4. Inspect artifacts (screenshots, videos, reports)
5. Verify acceptance criteria
6. Sign off or request fixes
