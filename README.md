# Weigh-In Sprint

A time-boxed feedback collection tool for gathering prioritized input from closed groups. Optimized for fast setup, easy participation, clear prioritization, and consolidated feedback.

## Documentation

- **[FUNCTIONAL_SPEC.md](docs/FUNCTIONAL_SPEC.md)** - What the product does
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - How it's built (infrastructure, services)
- **[DATA_MODEL.md](docs/DATA_MODEL.md)** - Database schema
- **[COMPONENTS.md](docs/COMPONENTS.md)** - Code inventory (services, routes, models)
- **[TEST_DESIGN.md](docs/TEST_DESIGN.md)** - Test strategy and philosophy
- **[TEST_EXECUTION.md](docs/TEST_EXECUTION.md)** - How to run tests (commands, setup, troubleshooting)
- **[PROJECT_PLAN.md](docs/plan/PROJECT_PLAN.md)** - Sprint breakdown, status, next priorities
- **[DELIVERY.md](docs/DELIVERY.md)** - Features shipped, tests passing, deployments
- **[DEPLOYMENT.md](docs/DEPLOYMENT.md)** - Infrastructure setup, deploy commands, monitoring

## Quick Start

### Local Development

```bash
# 1. Set up Python environment
cd src/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 2. Start Firestore emulator (separate terminal)
gcloud emulators firestore start --host-port=localhost:8080

# 3. Run backend server
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-dev"
export BASE_URL="http://localhost:8000"
uvicorn main:app --reload

# 4. Access application
# Homepage: http://localhost:8000/
# API docs: http://localhost:8000/docs
```

### Run Tests

```bash
# Start Firestore emulator first
gcloud emulators firestore start --host-port=localhost:8080

# Run all local tests
cd tests/local
./run_local_tests.sh
```

See **[TEST_EXECUTION.md](docs/TEST_EXECUTION.md)** for all test commands and troubleshooting.
