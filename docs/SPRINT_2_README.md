# Sprint 2: Sprint Creation & Admin Dashboard

## Quick Start

### 1. Install Dependencies
```bash
cd src/backend
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 2. Install Playwright Browsers
```bash
playwright install chromium
```

### 3. Start Firestore Emulator
```bash
# Terminal 1
gcloud emulators firestore start --host-port=localhost:8080
```

### 4. Start Backend Server
```bash
# Terminal 2
cd src/backend
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-dev"
export BASE_URL="http://localhost:8000"
export JWT_SECRET_KEY="dev-secret-key-change-in-production"
uvicorn main:app --reload
```

### 5. Run UAT Tests
```bash
# Terminal 3
cd tests/uat/sprint-2
./run-all.sh
```

---

## What's New in Sprint 2

### User-Facing Features
1. **Sprint Creation Form** - Beautiful, responsive form with real-time validation
2. **Confirmation Page** - Display both public and admin URLs with copy buttons
3. **Admin Dashboard** - View sprint stats, configuration, and manage sprint
4. **Sprint Editing** - Edit sprint details before start date
5. **State Management** - Automatic transitions: scheduled → active → closed

### Technical Implementation
- **Frontend**: Jinja2 templates + Tailwind CSS (CDN) + Vanilla JS
- **No Node.js**: Python-only stack as requested
- **Static Files**: Served via FastAPI StaticFiles
- **Testing**: Playwright Python for E2E tests
- **Lifecycle**: Cron endpoint for state transitions

---

## Architecture

```
┌─────────────────┐
│   Browser       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI        │
│  + Jinja2       │
│  + Static Files │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Firestore      │
│  (sprints)      │
└─────────────────┘
```

---

## URL Structure

### Public URLs
- `/` - Sprint creation form
- `/sprint/{sprint_id}` - Public sprint view (Sprint 3)

### Admin URLs
- `/sprint/{sprint_id}/confirmation?admin_token={token}` - Post-creation confirmation
- `/sprint/{sprint_id}/admin/{admin_token}` - Admin dashboard
- `/sprint/{sprint_id}/admin/{admin_token}/edit` - Edit sprint

### API URLs
- `POST /api/v1/sprints` - Create sprint
- `GET /api/v1/sprints/{sprint_id}` - Get sprint
- `PATCH /api/v1/sprints/{sprint_id}` - Update sprint
- `POST /cron/update-sprint-states` - **Cron endpoint**: hourly transition cron

---

## Testing

### Test Structure
```
tests/uat/sprint-2/
├── sprint_creation.e2e.py    # 12 tests - Creation flow
├── admin_access.e2e.py       # 8 tests - Admin authentication
├── sprint_lifecycle.test.py  # 6 tests - State transitions
├── conftest.py               # Pytest configuration
├── pytest.ini                # Test settings
└── run-all.sh                # Test runner
```

### Run Individual Test Files
```bash
# Creation flow tests
pytest sprint_creation.e2e.py -v --headed

# Admin access tests
pytest admin_access.e2e.py -v --headed

# Lifecycle unit tests
pytest sprint_lifecycle.test.py -v
```

### Test Options
- `--headed` - Show browser window
- `--screenshot=only-on-failure` - Capture screenshots on failure
- `--video=retain-on-failure` - Record video on failure
- `-v` - Verbose output

---

## Development Workflow

### Local Development
1. Start Firestore emulator
2. Start FastAPI server with `--reload`
3. Make changes to templates/JS/CSS
4. Refresh browser to see changes
5. Run tests to verify

### Adding New Templates
1. Create template in `src/backend/templates/`
2. Add route in `src/backend/routes/sprint_routes.py`
3. Add static assets in `public/`
4. Create E2E test in `tests/uat/sprint-2/`

### Debugging
- **Backend logs**: Check terminal running uvicorn
- **Browser console**: Check for JS errors
- **Playwright traces**: Use `--tracing=on` for detailed traces
- **Screenshots**: Check `test-results/` after test failures

---

## Deployment

### Staging Deployment
```bash
# From project root
./infrastructure/scripts/deploy.sh staging
```

### Production Deployment
```bash
./infrastructure/scripts/deploy.sh production
```

### Post-Deployment
1. Verify health endpoint: `curl https://weighin.link/health`
2. Test sprint creation manually
3. Run UAT tests against staging
4. Check Cloud Monitoring for errors

---

## Troubleshooting

### "Template not found" error
- Check template path in `templates/` directory
- Verify `Jinja2Templates(directory="src/backend/templates")` in routes

### Static files not loading
- Verify `app.mount("/static", StaticFiles(directory="public"))` in main.py
- Check file paths use `/static/` prefix
- Ensure `public/` directory exists at project root

### Tests failing with "Connection refused"
- Ensure backend server is running on http://localhost:8000
- Check `BASE_URL` in test files matches server URL
- Verify Firestore emulator is running

### Playwright browser not found
- Run `playwright install chromium`
- Check `~/.cache/ms-playwright` directory exists

### State transitions not working
- Verify cron endpoint is being called
- Check Cloud Scheduler configuration
- Test manually: `curl -X POST http://localhost:8000/cron/update-sprint-states`

---

## Next Sprint Preview

**Sprint 3: Participant Flow & Topics**
- Participant identification modal
- Email verification system
- Browser fingerprinting
- Pseudonym generation (adjective + animal)
- Topic creation form (200-500 chars)
- Topic listing and display
- Duplicate detection (LLM-based)

---

## Resources

- **Functional Spec**: `docs/specs/weighin_sprint_functional_spec.md`
- **Architecture**: `docs/specs/architecture_gcp.md`
- **Roadmap**: `docs/plan/ROADMAP.md`
- **Sprint 1 Report**: `docs/plan/SPRINT_1_REPORT.md`
- **Deliverables**: `docs/plan/SPRINT_2_DELIVERABLES.md`

---

**Status**: ✅ Implementation Complete  
**Branch**: `feat/sprint-2-creation-admin`  
**Next**: Deploy to staging and run UAT
