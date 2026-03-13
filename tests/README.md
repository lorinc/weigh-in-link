# Testing Guide — Weigh-In Sprint

This directory contains all tests for the Weigh-In Sprint project, organized by environment and test type for clarity and ease of use.

## Quick Start

### Local Tests (Mocked Firebase)
```bash
# Start Firestore emulator in separate terminal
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

## Directory Structure

```
tests/
├── local/                          # Local tests with mocked Firebase
│   ├── backend/
│   │   ├── unit/                   # Unit tests (isolated, fast)
│   │   │   ├── test_auth.py
│   │   │   ├── test_sprint_models.py
│   │   │   ├── test_sprint_service.py
│   │   │   └── test_lifecycle_service.py
│   │   └── integration/            # Integration tests (with emulator)
│   │       └── test_api_endpoints.py
│   ├── frontend/                   # Frontend tests (future)
│   │   └── unit/
│   └── run_local_tests.sh          # Local test runner
│
├── staging/                        # Staging environment tests
│   ├── backend/                    # API tests
│   │   ├── test_api_health.py
│   │   ├── test_auth_tokens.py
│   │   └── test_sprint_crud.py
│   ├── integration/                # Integration tests
│   ├── e2e/                        # End-to-end browser tests
│   │   ├── test_sprint_creation.py
│   │   ├── test_admin_access.py
│   │   └── conftest.py
│   └── run_staging_tests.sh        # Staging test runner
│
├── production/                     # Production smoke tests
│   ├── test_health_check.py
│   └── run_production_tests.sh
│
├── uat/                            # Manual UAT documentation
│   ├── sprint_1_acceptance.md
│   └── sprint_2_acceptance.md
│
├── fixtures/                       # Shared test data
│   ├── sprints.json
│   ├── participants.json
│   └── topics.json
│
└── helpers/                        # Shared test utilities
    ├── firebase_mock.py
    ├── api_client.py
    └── assertions.py
```

## Test Types

### Local Tests (`tests/local/`)
- **Purpose**: Fast feedback during development
- **Environment**: Firestore emulator (localhost:8080)
- **Framework**: pytest
- **Speed**: Fast (< 1s per test)
- **Coverage**: Unit and integration tests

**Unit Tests** (`local/backend/unit/`)
- Test individual functions and classes in isolation
- Mock external dependencies
- No database required
- Examples: auth service, data models, business logic

**Integration Tests** (`local/backend/integration/`)
- Test API endpoints with Firestore emulator
- Verify database interactions
- Test complete request/response cycles

### Staging Tests (`tests/staging/`)
- **Purpose**: Validate deployments before production
- **Environment**: Staging Cloud Run instance
- **Framework**: pytest + Playwright
- **Speed**: Medium (1-10s per test)
- **Coverage**: API, integration, and E2E tests

**Backend Tests** (`staging/backend/`)
- API health checks
- Authentication flows
- CRUD operations
- Validates against real staging environment

**E2E Tests** (`staging/e2e/`)
- Browser automation with Playwright
- Complete user flows (sprint creation, admin access)
- Visual regression testing
- Run with `--headed` flag to see browser

### Production Tests (`tests/production/`)
- **Purpose**: Verify production is operational
- **Environment**: Production Cloud Run instance
- **Framework**: pytest
- **Speed**: Fast (< 5s per test)
- **Coverage**: Non-destructive smoke tests only

**Smoke Tests**
- Health endpoint checks
- Homepage loads
- Critical paths accessible
- No data modification

### UAT (`tests/uat/`)
- **Purpose**: Manual acceptance testing documentation
- **Format**: Markdown checklists
- **Usage**: Sprint completion validation

## Environment Setup

### Prerequisites
```bash
# Python dependencies
pip install pytest pytest-playwright requests google-cloud-firestore

# Playwright browsers (for E2E tests)
playwright install
```

### Environment Variables

**Local Testing:**
```bash
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-test"
export ENVIRONMENT="test"
```

**Staging Testing:**
```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
export GCP_PROJECT_ID="weighin-link-staging"
```

**Production Testing:**
```bash
export PRODUCTION_URL="https://weighin.link"
export GCP_PROJECT_ID="weighin-link-prod"
```

## Running Tests

### By Environment

**Local (with emulator):**
```bash
# Terminal 1: Start emulator
gcloud emulators firestore start --host-port=localhost:8080

# Terminal 2: Run tests
cd tests/local
./run_local_tests.sh
```

**Staging:**
```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
cd tests/staging
./run_staging_tests.sh
```

**Production:**
```bash
export PRODUCTION_URL="https://weighin.link"
cd tests/production
./run_production_tests.sh
```

### By Test Type

**All unit tests:**
```bash
pytest tests/local/backend/unit/ -v
```

**All backend API tests:**
```bash
export STAGING_URL="https://..."
pytest tests/staging/backend/ -v
```

**All E2E tests:**
```bash
export STAGING_URL="https://..."
pytest tests/staging/e2e/ -v --headed
```

**Specific test file:**
```bash
pytest tests/local/backend/unit/test_auth.py -v
```

**Specific test function:**
```bash
pytest tests/local/backend/unit/test_auth.py::TestAuthService::test_generate_admin_token -v
```

### With Coverage

```bash
pytest tests/local/backend/ --cov=src/backend --cov-report=html
```

## Firebase Emulator Setup

The Firestore emulator is required for local testing.

**Start emulator:**
```bash
gcloud emulators firestore start --host-port=localhost:8080
```

**Verify emulator is running:**
```bash
nc -z localhost 8080 && echo "Emulator running" || echo "Emulator not running"
```

**Environment variable:**
```bash
export FIRESTORE_EMULATOR_HOST="localhost:8080"
```

The emulator provides:
- Isolated test database
- No cost for operations
- Fast reset between tests
- No production data risk

## Test Fixtures

Shared test data is in `tests/fixtures/`:

**sprints.json** - Sample sprint data
**participants.json** - Sample participant data
**topics.json** - Sample topic data

Load fixtures in tests:
```python
import json
from pathlib import Path

def load_fixture(name):
    fixture_path = Path(__file__).parent.parent / "fixtures" / f"{name}.json"
    return json.loads(fixture_path.read_text())

# Usage
sprint_data = load_fixture("sprints")
```

## Test Helpers

Shared utilities in `tests/helpers/`:

**firebase_mock.py** - Firebase emulator helpers
**api_client.py** - HTTP request helpers
**assertions.py** - Custom assertions

Example:
```python
from tests.helpers.api_client import create_sprint, get_sprint

sprint = create_sprint(title="Test Sprint")
retrieved = get_sprint(sprint["sprint_id"])
```

## Troubleshooting

### Emulator Not Running
```
Error: Connection refused on localhost:8080
```
**Solution**: Start the Firestore emulator in a separate terminal

### Import Errors
```
ModuleNotFoundError: No module named 'src'
```
**Solution**: Run pytest from project root, not from tests/ directory

### E2E Tests Fail
```
playwright._impl._api_types.Error: Browser closed
```
**Solution**: Install Playwright browsers: `playwright install`

### Staging URL Not Set
```
ERROR: STAGING_URL environment variable is required
```
**Solution**: Export the staging URL before running tests

### Permission Denied
```
Permission denied: ./run_local_tests.sh
```
**Solution**: Make script executable: `chmod +x tests/local/run_local_tests.sh`

## CI/CD Integration

Tests run automatically in GitHub Actions:

**On Pull Request:**
- Local unit tests
- Local integration tests
- Linting and formatting

**On Merge to Main:**
- Deploy to staging
- Run staging tests
- Manual approval for production

**On Production Deploy:**
- Run production smoke tests
- Alert on failures

See `.github/workflows/` for configuration.

## Best Practices

1. **Test Independence**: Each test should run independently
2. **Fast Feedback**: Unit tests should be < 100ms
3. **Clear Names**: Test names should describe what they test
4. **Arrange-Act-Assert**: Structure tests clearly
5. **Minimal Mocking**: Use real emulator when possible
6. **Clean Up**: Always clean up test data
7. **Environment Isolation**: Never test against production data

## Coverage Goals

| Test Type | Minimum | Target |
|-----------|---------|--------|
| Unit | 70% | 80% |
| Integration | 60% | 70% |
| E2E | Critical paths | All user flows |

## Related Documentation

- **Functional Spec**: `docs/specs/weighin_sprint_functional_spec.md`
- **Implementation**: `docs/SPRINT_1_IMPLEMENTATION.md`, `docs/SPRINT_2_IMPLEMENTATION.md`
- **Deployment**: `docs/deployment/V2/`
- **Architecture**: `docs/specs/architecture_gcp.md`

## Questions?

For test-related questions:
1. Check this README
2. Review test examples in `tests/local/backend/unit/`
3. Check implementation docs in `docs/`
