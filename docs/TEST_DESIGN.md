# Test Design

## Test Strategy

### Test Pyramid

```
        /----\
       /E2E   \         End-to-End (Browser automation)
      /--------\
     / Integrtn \       Integration (API + Firestore emulator)
    /------------\
   /    Unit      \     Unit (Isolated, mocked dependencies)
  /----------------\
```

### Test Types

**Unit Tests**
- Test individual functions and classes in isolation
- Mock external dependencies (Firestore, external APIs)
- Fast execution (< 100ms per test)
- High coverage target (≥ 80%)

**Integration Tests**
- Test API endpoints with Firestore emulator
- Verify database interactions
- Test complete request/response cycles
- Medium execution time (1-10s per test)
- Coverage target (≥ 70%)

**End-to-End Tests**
- Browser automation with Playwright
- Complete user flows (sprint creation, participant identification, topic creation)
- Visual regression testing
- Slower execution (10-60s per test)
- Critical paths coverage

**Smoke Tests**
- Non-destructive production health checks
- Health endpoint verification
- Homepage loads
- Critical paths accessible
- Fast execution (< 5s per test)

## Test Organization

### Directory Structure

```
tests/
├── local/                          # Local tests with Firestore emulator
│   ├── backend/
│   │   ├── unit/                   # Unit tests (isolated, fast)
│   │   └── integration/            # Integration tests (with emulator)
│   ├── frontend/                   # Frontend tests (future)
│   └── run_local_tests.sh          # Local test runner
│
├── staging/                        # Staging environment tests
│   ├── backend/                    # API tests
│   ├── integration/                # Integration tests
│   ├── e2e/                        # End-to-end browser tests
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

## Test Coverage Requirements

| Test Type | Minimum | Target |
|-----------|---------|--------|
| Unit | 70% | 80% |
| Integration | 60% | 70% |
| E2E | Critical paths | All user flows |

## Testing Frameworks

**Backend:**
- pytest - Test framework
- pytest-cov - Coverage reporting
- Playwright Python - E2E browser automation
- httpx - HTTP client for API testing

**Frontend (Future):**
- Jest - Test framework
- React Testing Library - Component testing
- Playwright - E2E testing

## Test Environments

### Local Environment
- **Purpose:** Fast feedback during development
- **Database:** Firestore emulator (localhost:8080)
- **Backend:** Local uvicorn server
- **Speed:** Fast (< 1s per test)

**Setup:**
```bash
# Terminal 1: Start Firestore emulator
gcloud emulators firestore start --host-port=localhost:8080

# Terminal 2: Run tests
export FIRESTORE_EMULATOR_HOST="localhost:8080"
cd tests/local
./run_local_tests.sh
```

### Staging Environment
- **Purpose:** Validate deployments before production
- **Database:** Staging Firestore instance
- **Backend:** Staging Cloud Run instance
- **Speed:** Medium (1-10s per test)

**Setup:**
```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
cd tests/staging
./run_staging_tests.sh
```

### Production Environment
- **Purpose:** Verify production is operational
- **Database:** Production Firestore instance
- **Backend:** Production Cloud Run instance
- **Speed:** Fast (< 5s per test)
- **Scope:** Non-destructive smoke tests only

**Setup:**
```bash
export PRODUCTION_URL="https://weighin.link"
cd tests/production
./run_production_tests.sh
```

## Test Data Management

### Fixtures
Shared test data is stored in `tests/fixtures/`:
- `sprints.json` - Sample sprint data
- `participants.json` - Sample participant data
- `topics.json` - Sample topic data

### Test Isolation
- Each test should be independent
- Clean up test data after each test
- Use unique identifiers to avoid conflicts
- Reset emulator state between test suites

### Data Factories
Use factory functions to generate test data:
```python
def create_test_sprint(**overrides):
    defaults = {
        "title": "Test Sprint",
        "welcome_message": "Welcome to test sprint",
        "starts_at": datetime.now(),
        "ends_at": datetime.now() + timedelta(days=7),
        "support_budget": 5
    }
    return {**defaults, **overrides}
```

## CI/CD Integration

### GitHub Actions Workflow

**On Pull Request:**
- Run unit tests
- Run integration tests (with Firestore emulator)
- Check code coverage (≥ 80%)
- Run linting and formatting checks
- Run security audit

**On Merge to Main:**
- Deploy to staging
- Run staging tests (backend + E2E)
- Manual approval gate
- Deploy to production (if approved)
- Run production smoke tests

**On Production Deploy:**
- Run production smoke tests
- Alert on failures
- Automatic rollback if critical tests fail

## Test Best Practices

### Test Independence
- Each test should run independently
- No shared state between tests
- Clean up resources after each test
- Use unique identifiers

### Fast Feedback
- Unit tests should be < 100ms
- Keep test suites fast
- Run unit tests on every save
- Run integration tests before commit

### Clear Names
- Test names should describe what they test
- Use descriptive assertion messages
- Follow naming convention: `test_<function>_<scenario>_<expected_result>`

### Arrange-Act-Assert
Structure tests clearly:
```python
def test_create_sprint_with_valid_data_returns_201():
    # Arrange
    sprint_data = create_test_sprint()
    
    # Act
    response = client.post("/api/v1/sprints", json=sprint_data)
    
    # Assert
    assert response.status_code == 201
    assert response.json()["title"] == sprint_data["title"]
```

### Minimal Mocking
- Use real Firestore emulator when possible
- Only mock external services (email, LLM)
- Avoid over-mocking (makes tests brittle)

### Clean Up
- Always clean up test data
- Use fixtures with teardown
- Reset database state between tests

### Environment Isolation
- Never test against production data
- Use separate test databases
- Use test-specific credentials

## Test Execution

### Run All Tests
```bash
# Local tests
cd tests/local
./run_local_tests.sh

# Staging tests
export STAGING_URL="https://..."
cd tests/staging
./run_staging_tests.sh

# Production tests
export PRODUCTION_URL="https://..."
cd tests/production
./run_production_tests.sh
```

### Run Specific Test Types
```bash
# Unit tests only
pytest tests/local/backend/unit/ -v

# Integration tests only
pytest tests/local/backend/integration/ -v

# E2E tests only
pytest tests/staging/e2e/ -v --headed
```

### Run Specific Test File
```bash
pytest tests/local/backend/unit/test_auth.py -v
```

### Run Specific Test Function
```bash
pytest tests/local/backend/unit/test_auth.py::TestAuthService::test_generate_admin_token -v
```

### Run with Coverage
```bash
pytest tests/local/backend/ --cov=src/backend --cov-report=html
```

## Firestore Emulator

### Setup
```bash
# Start emulator
gcloud emulators firestore start --host-port=localhost:8080

# Verify emulator is running
nc -z localhost 8080 && echo "Emulator running" || echo "Emulator not running"

# Set environment variable
export FIRESTORE_EMULATOR_HOST="localhost:8080"
```

### Benefits
- Isolated test database
- No cost for operations
- Fast reset between tests
- No production data risk

## UAT (User Acceptance Testing)

### UAT Process
Each sprint ends with a UAT session where:
1. Review the test plan
2. Watch tests execute live
3. Review logs and output
4. Inspect artifacts (screenshots, videos, reports)
5. Verify acceptance criteria
6. Sign off or request fixes

### UAT Artifacts
- Test results (JSON)
- Coverage reports (HTML)
- Screenshots (PNG)
- Videos (MP4)
- Test logs (TXT)
- Performance metrics (JSON)

## Performance Testing

### Load Testing
- Use Artillery or k6 for load testing
- Test with 1000 concurrent users
- Measure API latency (p50, p95, p99)
- Identify bottlenecks

### Benchmarks
- API latency p95 < 500ms
- Page load time < 2s
- Time to interactive < 3s

## Security Testing

### Security Audit
- Run bandit for Python security issues
- Check for exposed secrets
- Validate input sanitization
- Test authentication/authorization
- Verify HTTPS enforcement

### Dependency Scanning
- Run pip-audit for known vulnerabilities
- Keep dependencies up to date
- Monitor security advisories

## Regression Testing

### Automated Regression Suite
- All unit tests run on every commit
- Integration tests run on every PR
- E2E tests run on staging deploy
- Smoke tests run on production deploy

### Visual Regression
- Screenshot comparison for UI changes
- Playwright visual testing
- Alert on unexpected visual changes
