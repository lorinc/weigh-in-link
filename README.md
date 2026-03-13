# Weigh-In Sprint

A time-boxed feedback collection tool for gathering prioritized input from closed groups.

## Project Status

✅ **Sprint 1 Complete** - Foundation & Database  
✅ **Sprint 2 Complete** - Sprint Creation & Admin Dashboard  
🚧 **Sprint 3 In Progress** - Participant Flow & Topics

## Quick Links

- **[Functional Spec](docs/specs/weighin_sprint_functional_spec.md)** - Complete product specification
- **[Testing Guide](tests/README.md)** - How to run tests
- **[Roadmap](docs/plan/ROADMAP.md)** - Development plan
- **[Architecture](docs/specs/architecture_gcp.md)** - GCP infrastructure design
- **[Tech Stack](docs/specs/TECH_STACK.md)** - Technology choices

## Project Structure

```
weighin.link/
├── src/
│   └── backend/              # FastAPI backend
│       ├── models/           # Pydantic data models
│       ├── routes/           # API routes
│       ├── services/         # Business logic
│       ├── templates/        # Jinja2 templates
│       └── main.py           # Application entry point
│
├── tests/                    # All tests organized by environment
│   ├── local/                # Local tests (mocked Firebase)
│   │   ├── backend/
│   │   │   ├── unit/         # Unit tests
│   │   │   └── integration/  # Integration tests
│   │   └── run_local_tests.sh
│   │
│   ├── staging/              # Staging environment tests
│   │   ├── backend/          # API tests
│   │   ├── integration/      # Integration tests
│   │   ├── e2e/              # E2E browser tests
│   │   └── run_staging_tests.sh
│   │
│   ├── production/           # Production smoke tests
│   │   └── run_production_tests.sh
│   │
│   ├── uat/                  # Manual UAT checklists
│   ├── fixtures/             # Test data
│   └── helpers/              # Test utilities
│
├── docs/
│   ├── specs/                # Specifications
│   │   ├── weighin_sprint_functional_spec.md
│   │   ├── FIRESTORE_DATA_MODEL.md
│   │   ├── TECH_STACK.md
│   │   └── architecture_gcp.md
│   ├── plan/                 # Planning docs
│   │   └── ROADMAP.md
│   ├── deployment/           # Deployment docs
│   │   └── V2/
│   ├── SPRINT_1_IMPLEMENTATION.md
│   ├── SPRINT_1_IMPROVEMENTS_APPLIED.md
│   └── SPRINT_2_IMPLEMENTATION.md
│
├── infrastructure/           # Infrastructure as code
│   ├── cloudbuild/           # Cloud Build configs
│   ├── docker/               # Dockerfiles
│   ├── firestore/            # Firestore rules & indexes
│   └── scripts/              # Deployment scripts
│
├── public/                   # Static assets
│   ├── css/
│   └── js/
│
└── .github/
    └── workflows/            # CI/CD pipelines
```

## Getting Started

### Prerequisites

- Python 3.12+
- Google Cloud SDK
- Firestore emulator (for local testing)
- Playwright (for E2E tests)

### Local Development Setup

```bash
# 1. Clone repository
git clone <repo-url>
cd weighin.link

# 2. Set up Python environment
cd src/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your settings

# 4. Start Firestore emulator (separate terminal)
gcloud emulators firestore start --host-port=localhost:8080

# 5. Run backend server
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-dev"
export BASE_URL="http://localhost:8000"
uvicorn main:app --reload

# 6. Access application
# Homepage: http://localhost:8000/
# API docs: http://localhost:8000/docs
```

## Running Tests

### Local Tests (Mocked Firebase)

```bash
# Start Firestore emulator first
gcloud emulators firestore start --host-port=localhost:8080

# Run all local tests
cd tests/local
./run_local_tests.sh

# Run specific test types
./run_local_tests.sh unit
./run_local_tests.sh integration
```

### Staging Tests

```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
cd tests/staging
./run_staging_tests.sh

# Run specific test types
./run_staging_tests.sh backend
./run_staging_tests.sh e2e
```

### Production Smoke Tests

```bash
export PRODUCTION_URL="https://weighin.link"
cd tests/production
./run_production_tests.sh
```

See **[tests/README.md](tests/README.md)** for comprehensive testing guide.

## Technology Stack

- **Backend**: Python 3.12, FastAPI 0.109.0
- **Templates**: Jinja2
- **Styling**: Tailwind CSS (CDN)
- **Database**: Google Cloud Firestore
- **Authentication**: bcrypt, PyJWT
- **Testing**: pytest, Playwright
- **Deployment**: Cloud Run via Cloud Build
- **Infrastructure**: GCP (Cloud Run, Firestore, Cloud Build)

## Development Workflow

### For Bug Fixes

```bash
# 1. Create fix branch
git checkout -b fix/description

# 2. Write test that reproduces bug
pytest tests/local/backend/unit/test_feature.py -v

# 3. Implement minimal fix
# Edit source files

# 4. Verify fix
pytest tests/local/backend/unit/test_feature.py -v

# 5. Run all tests
cd tests/local
./run_local_tests.sh

# 6. Commit and push
git add <files>
git commit -m "fix: description"
git push origin fix/description
```

### For New Features

```bash
# 1. Create feature branch
git checkout -b feat/feature-name

# 2. Write tests first (TDD)
# Create test file in tests/local/backend/unit/

# 3. Implement feature
# Create/modify source files

# 4. Run tests
cd tests/local
./run_local_tests.sh

# 5. Commit and push
git add <files>
git commit -m "feat: description"
git push origin feat/feature-name
```

## Deployment

### Staging

```bash
./infrastructure/scripts/deploy.sh staging
```

### Production

```bash
./infrastructure/scripts/deploy.sh production
```

Deployments are also automated via GitHub Actions:
- **Staging**: On merge to `main`
- **Production**: Manual approval after staging tests pass

## Sprint Progress

| Sprint | Status | Focus | Tests |
|--------|--------|-------|-------|
| 1 | ✅ Complete | Foundation & Database | 38 tests |
| 2 | ✅ Complete | Sprint Creation & Admin | 26 tests |
| 3 | 🚧 In Progress | Participant Flow & Topics | TBD |
| 4 | 📋 Planned | Support System & Notes | TBD |
| 5 | 📋 Planned | Moderation & LLM | TBD |
| 6 | 📋 Planned | Production Hardening | TBD |

## Key Features Implemented

### Sprint 1
- ✅ Firestore database with security rules
- ✅ Admin token generation (256-bit, bcrypt)
- ✅ Session token generation (JWT)
- ✅ Sprint CRUD API endpoints
- ✅ Comprehensive test suite

### Sprint 2
- ✅ Sprint creation form UI
- ✅ Admin dashboard
- ✅ Sprint editing (before start date)
- ✅ Lifecycle state management
- ✅ E2E browser tests

## Documentation

### Specifications
- **[Functional Spec](docs/specs/weighin_sprint_functional_spec.md)** - Complete product requirements
- **[Data Model](docs/specs/FIRESTORE_DATA_MODEL.md)** - Database schema
- **[Architecture](docs/specs/architecture_gcp.md)** - Infrastructure design
- **[Tech Stack](docs/specs/TECH_STACK.md)** - Technology decisions

### Implementation
- **[Sprint 1](docs/SPRINT_1_IMPLEMENTATION.md)** - Foundation implementation
- **[Sprint 1 Improvements](docs/SPRINT_1_IMPROVEMENTS_APPLIED.md)** - Lessons learned
- **[Sprint 2](docs/SPRINT_2_IMPLEMENTATION.md)** - UI implementation

### Testing
- **[Testing Guide](tests/README.md)** - Comprehensive testing documentation
- **[UAT Checklists](tests/uat/)** - Sprint acceptance criteria

### Deployment
- **[Deployment V2](docs/deployment/V2/)** - Current deployment process
- **[Security](docs/deployment/SECURITY.md)** - Security considerations
- **[Cost Monitoring](docs/deployment/COST_MONITORING.md)** - Budget alerts & cost protection

## Quality Standards

- **Test Coverage**: ≥ 80% for unit tests
- **Code Quality**: Enforced by ruff linter
- **Type Safety**: Type hints throughout Python code
- **Security**: No secrets in code, environment-based config
- **Documentation**: All features documented

## Environment Variables

Required environment variables (see `src/backend/.env.example`):

```bash
# Required
ENVIRONMENT=development|staging|production
GCP_PROJECT_ID=weighin-link-dev
JWT_SECRET_KEY=<secret>
ADMIN_TOKEN_SALT_ROUNDS=12
BASE_URL=http://localhost:8000

# Optional (local development)
FIRESTORE_EMULATOR_HOST=localhost:8080
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

## Troubleshooting

### Emulator Not Running
```
Error: Connection refused on localhost:8080
```
**Solution**: Start Firestore emulator: `gcloud emulators firestore start --host-port=localhost:8080`

### Import Errors
```
ModuleNotFoundError: No module named 'src'
```
**Solution**: Run pytest from project root, activate venv

### Port Already in Use
```
Error: Address already in use
```
**Solution**: Kill existing process: `lsof -ti:8000 | xargs kill -9`

See **[tests/README.md](tests/README.md)** for more troubleshooting.

## Contributing

1. Read the functional spec and implementation docs
2. Create feature/fix branch
3. Write tests first (TDD approach)
4. Implement cleanly
5. Run quality checks: `./infrastructure/scripts/preflight-check.sh local`
6. Open PR with clear description
7. Address review feedback

## License

Private project - All rights reserved

## Contact

For questions:
- Review documentation in `docs/`
- Check test examples in `tests/`
- Consult the roadmap for sprint context
