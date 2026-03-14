# Test Execution

## Quick Start

```bash
# Start Firestore emulator (separate terminal)
gcloud emulators firestore start --host-port=localhost:8080

# Run all local tests
cd tests/local
./run_local_tests.sh
```

## Run Commands

### Local Tests

```bash
# All local tests
cd tests/local && ./run_local_tests.sh

# Unit tests only
./run_local_tests.sh unit

# Integration tests only
./run_local_tests.sh integration

# Specific file
pytest tests/local/backend/unit/test_auth.py -v

# Specific function
pytest tests/local/backend/unit/test_auth.py::TestAuthService::test_generate_admin_token -v

# With coverage
pytest tests/local/backend/ --cov=src/backend --cov-report=html
```

### Staging Tests

```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
cd tests/staging
./run_staging_tests.sh

# Backend tests only
./run_staging_tests.sh backend

# E2E tests only
./run_staging_tests.sh e2e

# E2E with visible browser
pytest tests/staging/e2e/ -v --headed
```

### Production Tests

```bash
export PRODUCTION_URL="https://weighin.link"
cd tests/production
./run_production_tests.sh
```

## Environment Setup

### Prerequisites

```bash
# Python dependencies
pip install pytest pytest-playwright requests google-cloud-firestore

# Playwright browsers (for E2E)
playwright install
```

### Environment Variables

**Local:**
```bash
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-test"
export ENVIRONMENT="test"
```

**Staging:**
```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
export GCP_PROJECT_ID="weighin-link-staging"
```

**Production:**
```bash
export PRODUCTION_URL="https://weighin.link"
export GCP_PROJECT_ID="weighin-link-prod"
```

## Firestore Emulator

**Start:**
```bash
gcloud emulators firestore start --host-port=localhost:8080
```

**Verify running:**
```bash
nc -z localhost 8080 && echo "Running" || echo "Not running"
```

**Environment variable:**
```bash
export FIRESTORE_EMULATOR_HOST="localhost:8080"
```

## Troubleshooting

### Emulator Not Running
```
Error: Connection refused on localhost:8080
```
Start emulator: `gcloud emulators firestore start --host-port=localhost:8080`

### Import Errors
```
ModuleNotFoundError: No module named 'src'
```
Run pytest from project root, not from tests/ directory

### E2E Tests Fail
```
playwright._impl._api_types.Error: Browser closed
```
Install browsers: `playwright install`

### Staging URL Not Set
```
ERROR: STAGING_URL environment variable is required
```
Export staging URL: `export STAGING_URL="https://..."`

### Permission Denied
```
Permission denied: ./run_local_tests.sh
```
Make executable: `chmod +x tests/local/run_local_tests.sh`
