# Components

## Backend Services

### Authentication Service
**File:** `src/backend/services/auth.py`

**Purpose:** Token generation and validation for admin and participant authentication

**Functions:**
- `generate_admin_token()` - Generate 256-bit secure admin token
- `hash_admin_token()` - Hash admin token with bcrypt
- `verify_admin_token()` - Validate admin token against hash
- `generate_session_token()` - Generate JWT session token for participants
- `validate_session_token()` - Validate and decode JWT session token

### Sprint Service
**File:** `src/backend/services/sprint_service.py`

**Purpose:** Sprint CRUD operations and lifecycle management

**Functions:**
- `create_sprint()` - Create new sprint with validation
- `get_sprint()` - Retrieve sprint by ID
- `update_sprint()` - Update sprint (admin-only, before start date)
- `archive_sprint()` - Archive sprint (admin-only)
- `validate_sprint_dates()` - Ensure end date is after start date

### Lifecycle Service
**File:** `src/backend/services/lifecycle_service.py`

**Purpose:** Sprint state transitions (scheduled → active → closed)

**Functions:**
- `update_sprint_states()` - Check and update all sprint states based on current time
- `get_sprint_state()` - Determine current state of a sprint
- `is_sprint_active()` - Check if a sprint is currently active
- `can_edit_sprint()` - Check if sprint can be edited (before start date)

### Participant Service
**File:** `src/backend/services/participant_service.py`

**Purpose:** Participant identification, session management, and authentication

**Functions:**
- `identify_participant()` - Complete identification flow (fingerprint check, pseudonym generation, session token)
- `create_participant()` - Create new participant record
- `get_participant()` - Retrieve participant by ID
- `get_participant_by_fingerprint()` - Find existing participant via fingerprint
- `validate_session()` - Validate participant session token
- `generate_session_token()` - Create JWT session token
- `validate_name()` - Validate participant name (1-50 chars)
- `validate_email()` - Validate email format

### Pseudonym Service
**File:** `src/backend/services/pseudonym_service.py`

**Purpose:** Generate unique random pseudonyms (adjective + animal)

**Functions:**
- `generate_pseudonym()` - Generate random "Adjective Animal" pseudonym
- `is_pseudonym_unique()` - Check uniqueness within sprint
- `validate_pseudonym()` - Validate pseudonym format

**Data:**
- 90+ adjectives (Green, Highland, Crimson, Azure, Golden, etc.)
- 90+ animals (Porcupine, Manta, Falcon, Elephant, Sparrow, etc.)
- 8,100+ unique combinations

### Fingerprint Service
**File:** `src/backend/services/fingerprint_service.py`

**Purpose:** Browser fingerprinting for duplicate detection

**Functions:**
- `generate_fingerprint_hash()` - Create SHA-256 hash from fingerprint data
- `validate_fingerprint()` - Validate required fingerprint fields
- `log_fingerprint()` - Store fingerprint log in Firestore
- `check_duplicate_fingerprint()` - Detect duplicate participation attempts

**Required Fields:**
- user_agent
- screen_resolution
- timezone
- canvas_hash
- webgl_hash

### Email Verification Service
**File:** `src/backend/services/email_verification_service.py`

**Purpose:** Email verification with 6-digit codes

**Functions:**
- `generate_verification_code()` - Generate 6-digit code
- `send_verification_code()` - Send code via email (interface for SendGrid/SES)
- `verify_code()` - Validate verification code
- `check_rate_limit()` - Rate limiting (max 3 attempts per 5 minutes)
- `cleanup_expired_codes()` - Remove expired verification codes

**Configuration:**
- Code expiry: 15 minutes
- Case-insensitive email matching

### Topic Service
**File:** `src/backend/services/topic_service.py`

**Purpose:** Topic creation, search, and duplicate detection

**Functions:**
- `create_topic()` - Create topic with 200-500 character validation
- `get_topic()` - Retrieve topic by ID
- `list_topics()` - List all topics in sprint (sorted by support count)
- `search_topics()` - Search topics by keyword
- `check_duplicates()` - Find similar topics using Jaccard similarity
- `get_character_count_label()` - Get feedback label for character count
- `check_rate_limit()` - Rate limiting (3 topics per 24 hours)
- `validate_topic_length()` - Ensure 200-500 characters

**Character Count Labels:**
- 0-199: "Write more please" (red)
- 200-299: "Short, but okay" (yellow)
- 300-400: "Perfect" (green)
- 401-475: "Bit wordy" (yellow)
- 476-500: "Too much" (orange)
- 500+: "Cannot write more" (blocked)

### Support Service
**File:** `src/backend/services/support_service.py`

**Purpose:** Support allocation, budget tracking, and validation

**Functions:**
- `get_support_budget()` - Get participant's support budget (total, allocated, remaining)
- `add_support()` - Add supports to a topic (validates budget and per-topic cap)
- `remove_support()` - Remove supports from a topic
- `get_participant_allocations()` - Get all support allocations for a participant

**Validation:**
- Per-topic cap: Maximum 2 supports per topic
- Budget enforcement: Default 5 supports per participant
- Sprint must be active for add/remove operations
- Cannot support archived or removed topics

### Note Service
**File:** `src/backend/services/note_service.py`

**Purpose:** Participant and creator notes on topics

**Functions:**
- `create_participant_note()` - Create participant note (one per topic)
- `update_participant_note()` - Update participant's note
- `create_creator_note()` - Create creator note (admin)
- `update_creator_note()` - Update creator note
- `get_topic_notes()` - Get all notes for a topic (creator notes pinned, participant notes randomized)

**Validation:**
- Note length: Maximum 300 characters
- One participant note per topic
- Sprint must be active for participant notes
- Creator can add notes even after sprint closes
- Removed notes excluded from listing

## Backend Routes

### Sprint Routes
**File:** `src/backend/routes/sprint_routes.py`

**Purpose:** Template rendering for sprint creation, participant view, and admin dashboard

**Endpoints:**
- `GET /` - Sprint creation form
- `GET /sprint/{id}` - Participant/visitor view (public sprint page)
- `GET /sprint/{id}/confirmation` - Confirmation page after creation
- `GET /sprint/{id}/admin/{token}` - Admin dashboard
- `GET /sprint/{id}/admin/{token}/edit` - Sprint edit form

### Participant Routes
**File:** `src/backend/routes/participant_routes.py`

**Purpose:** Participant identification and email verification

**Endpoints:**
- `POST /api/v1/sprints/{sprint_id}/identify` - Participant identification
- `POST /api/v1/sprints/{sprint_id}/verify-email/send` - Send verification code
- `POST /api/v1/sprints/{sprint_id}/verify-email/verify` - Verify email code
- `GET /api/v1/sprints/{sprint_id}/session/validate` - Validate session token

### Topic Routes
**File:** `src/backend/routes/topic_routes.py`

**Purpose:** Topic CRUD, search, and duplicate detection

**Endpoints:**
- `POST /api/v1/sprints/{sprint_id}/topics` - Create topic
- `GET /api/v1/sprints/{sprint_id}/topics` - List topics
- `GET /api/v1/sprints/{sprint_id}/topics/search` - Search topics
- `POST /api/v1/sprints/{sprint_id}/topics/check-duplicates` - Check for duplicates
- `GET /api/v1/sprints/{sprint_id}/topics/character-count` - Character count feedback
- `GET /api/v1/sprints/{sprint_id}/topics/{topic_id}` - Get single topic

### Support Routes
**File:** `src/backend/routes/support_routes.py`

**Purpose:** Support allocation and budget management

**Endpoints:**
- `GET /api/v1/sprints/{sprint_id}/supports/budget` - Get support budget
- `POST /api/v1/sprints/{sprint_id}/topics/{topic_id}/supports` - Add supports to topic
- `DELETE /api/v1/sprints/{sprint_id}/topics/{topic_id}/supports` - Remove supports from topic
- `GET /api/v1/sprints/{sprint_id}/supports/my-allocations` - Get participant's allocations

**Authentication:** Requires participant session token

### Note Routes
**File:** `src/backend/routes/note_routes.py`

**Purpose:** Participant and creator notes on topics

**Endpoints:**
- `POST /api/v1/sprints/{sprint_id}/topics/{topic_id}/notes` - Create participant note
- `PUT /api/v1/sprints/{sprint_id}/topics/{topic_id}/notes` - Update participant note
- `GET /api/v1/sprints/{sprint_id}/topics/{topic_id}/notes` - Get all notes for topic (public)
- `POST /api/v1/sprints/{sprint_id}/topics/{topic_id}/creator-notes` - Create creator note
- `PUT /api/v1/sprints/{sprint_id}/topics/{topic_id}/creator-notes/{note_id}` - Update creator note

**Authentication:** 
- Participant notes: Requires participant session token
- Creator notes: Admin token (TODO)
- Get notes: Public endpoint

## Backend Models

### Sprint Models
**File:** `src/backend/models/sprint.py`

**Purpose:** Pydantic models for sprint data validation

**Models:**
- `SprintCreate` - Sprint creation request
- `SprintUpdate` - Sprint update request
- `SprintResponse` - Sprint response with all fields
- `SprintState` - Enum (scheduled, active, closed, archived)

### Participant Models
**File:** `src/backend/models/participant.py`

**Purpose:** Pydantic models for participant data validation

**Models:**
- `ParticipantIdentify` - Identification request
- `ParticipantResponse` - Participant data response
- `ParticipantSession` - Session token response
- `EmailVerificationRequest` - Email verification request
- `EmailVerificationCode` - Verification code submission

### Topic Models
**File:** `src/backend/models/topic.py`

**Purpose:** Pydantic models for topic data validation

**Models:**
- `TopicCreate` - Topic creation request
- `TopicResponse` - Topic data response
- `TopicListResponse` - List of topics
- `TopicSearchResponse` - Search results
- `CharacterCountResponse` - Character count feedback
- `DuplicateCheckRequest` - Duplicate detection request
- `DuplicateCheckResponse` - Similar topics response

### Support Models
**File:** `src/backend/models/support.py`

**Purpose:** Pydantic models for support allocation validation

**Models:**
- `SupportAdd` - Add supports request (1-2 supports)
- `SupportRemove` - Remove supports request (1-2 supports)
- `SupportAllocationResponse` - Support allocation response
- `SupportBudgetResponse` - Budget information (total, allocated, remaining)
- `ParticipantSupportAllocation` - Single allocation record
- `ParticipantSupportsResponse` - All allocations for participant

### Note Models
**File:** `src/backend/models/note.py`

**Purpose:** Pydantic models for note validation

**Models:**
- `NoteCreate` - Create note request (max 300 chars)
- `NoteUpdate` - Update note request (max 300 chars)
- `ParticipantNoteResponse` - Participant note response
- `CreatorNoteResponse` - Creator note response
- `TopicNotesResponse` - All notes for a topic
- `NoteDraftSave` - Save draft to session (TODO)
- `NoteDraftResponse` - Draft note response (TODO)

## Templates

### Base Template
**File:** `src/backend/templates/base.html`

**Purpose:** Base HTML template with Tailwind CSS

**Features:**
- Tailwind CSS via CDN
- Responsive meta tags
- Common header/footer structure

### Sprint Creation
**File:** `src/backend/templates/sprint/create.html`

**Purpose:** Sprint creation form

**Features:**
- Form validation
- Character counters
- Duration-based date selection (1, 3, 5, 7, 14 days)
- Segmented control UI for duration selection
- Pinned start date (current time)
- Real-time date preview

### Confirmation Page
**File:** `src/backend/templates/sprint/confirmation.html`

**Purpose:** Display URLs after sprint creation

**Features:**
- Public URL display
- Admin URL display
- Copy-to-clipboard functionality

### Admin Dashboard
**File:** `src/backend/templates/sprint/admin_dashboard.html`

**Purpose:** Admin view of sprint

**Features:**
- Sprint stats display
- Configuration view
- Edit sprint link (if before start date)

### Sprint Edit
**File:** `src/backend/templates/sprint/edit.html`

**Purpose:** Edit sprint details

**Features:**
- Pre-filled form with current values
- Validation
- Lock after start date

### Sprint View
**File:** `src/backend/templates/sprint/view.html`

**Purpose:** Participant/visitor view of sprint

**Features:**
- Topic list with support counts
- Support buttons (👍 icons, max 2 per topic)
- Support budget display
- Notes modal for viewing/editing participant notes
- 1-second button disable after click to prevent duplicate requests
- Session-based draft persistence for notes

## Static Assets

### CSS
**File:** `public/css/styles.css`

**Purpose:** Custom CSS styles

**Features:**
- Form styling
- Button styles
- Segmented control component
- Layout utilities

### JavaScript
**File:** `public/js/sprint-form.js`

**Purpose:** Form validation and submission

**Features:**
- Character counter updates
- Duration-based date calculation
- Real-time date preview updates
- Form submission handling
- Copy-to-clipboard

## Infrastructure

### Firestore Rules
**File:** `infrastructure/firestore/firestore.rules`

**Purpose:** Security rules for Firestore access control

**Rules:**
- Sprint documents readable by anyone
- Participants can only read/write their own data
- Topics readable by anyone, writable by creator or admin
- Support allocations private to each participant
- Creator notes require admin authentication
- Reports only visible to admins

### Firestore Indexes
**File:** `infrastructure/firestore/firestore.indexes.json`

**Purpose:** Composite indexes for efficient queries

**Indexes:**
- topics: `is_archived` (asc) + `support_count` (desc)
- topics: `participant_id` (asc) + `created_at` (desc)
- support_allocations: `participant_id` (asc) + `created_at` (desc)

### Dockerfiles
**File:** `infrastructure/docker/backend.Dockerfile`

**Purpose:** Backend container image

**Configuration:**
- Python 3.12 base image
- FastAPI + Uvicorn
- Production dependencies only
- ~100MB final image size

### Cloud Build Configs
**Files:**
- `infrastructure/cloudbuild/cloudbuild-staging.yaml` - Staging deployment
- `infrastructure/cloudbuild/cloudbuild-production.yaml` - Production deployment

**Purpose:** CI/CD pipeline configuration

**Stages:**
- Build container
- Run tests
- Deploy to Cloud Run
- Run smoke tests

### Deployment Scripts
**File:** `infrastructure/scripts/deploy.sh`

**Purpose:** Manual deployment script

**Usage:**
- `./deploy.sh staging` - Deploy to staging
- `./deploy.sh production` - Deploy to production

**File:** `infrastructure/scripts/preflight-check.sh`

**Purpose:** Pre-commit quality checks

**Checks:**
- Linting (ruff)
- Formatting
- Type checking
- Unit tests
- Security audit
- Dependency vulnerabilities

## Frontend (Future)

## Developer Dashboard (Admin Tool)

### Developer Dashboard Service
**Location:** `src/dev-dashboard/` (Standalone Cloud Run service)

**Purpose:** Admin interface for sprint management (list, archive, delete)

**Deployment:** Separate Cloud Run service protected by IAM authentication

**Access:** 
- `gcloud run services proxy weighin-dev-dashboard --port=8080 --region=europe-west1`
- Requires Cloud Run IAM permission (`roles/run.invoker`)

**Endpoints:**
- `GET /` - Dashboard UI (HTML with TailwindCSS)
- `GET /api/sprints` - List all sprints with stats (participant count, topic count)
- `POST /api/sprints/{id}/archive` - Archive sprint
- `DELETE /api/sprints/{id}` - Permanently delete sprint and all subcollections
- `GET /health` - Health check

**Security:**
- Deployed with `--no-allow-unauthenticated` flag
- Only accessible via GCP IAM authentication
- No public web access possible
- Completely invisible to bots and unauthorized users

**Features:**
- Sprint listing with state and statistics
- Archive functionality (sets `is_archived: true`)
- Cascade delete (removes sprint, participants, topics, notes, verifications, fingerprints)
- Audit logging for all delete operations (Cloud Logging)
- Error handling with generic UI messages and detailed logs

**Files:**
- `main.py` - FastAPI application
- `requirements.txt` - Dependencies (FastAPI, Uvicorn, google-cloud-firestore)
- `Dockerfile` - Container image definition
- `deploy.sh` - Deployment script
- `test_local.sh` - Local testing script (requires Firestore emulator)

---

Frontend components will be added in future sprints using:
- Next.js 14+ with App Router
- React 18+
- TailwindCSS
- shadcn/ui components
- Lucide icons
