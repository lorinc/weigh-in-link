#!/bin/bash
# Run local tests with mocked Firebase (Firestore emulator)
#
# Usage:
#   ./run_local_tests.sh              # Run all local tests
#   ./run_local_tests.sh unit         # Run only unit tests
#   ./run_local_tests.sh integration  # Run only integration tests

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "=========================================="
echo "Running Local Tests (Mocked Firebase)"
echo "=========================================="
echo ""

# Check if Firestore emulator is running
if ! nc -z localhost 8080 2>/dev/null; then
    echo "⚠️  WARNING: Firestore emulator not detected on localhost:8080"
    echo ""
    echo "To start the emulator, run in a separate terminal:"
    echo "  gcloud emulators firestore start --host-port=localhost:8080"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Set environment variables for local testing
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-test"
export ENVIRONMENT="test"

# Determine which tests to run
TEST_PATH="${1:-backend}"

case "$TEST_PATH" in
    unit)
        echo "Running unit tests only..."
        cd "$PROJECT_ROOT"
        pytest tests/local/backend/unit/ -v --tb=short
        ;;
    integration)
        echo "Running integration tests only..."
        cd "$PROJECT_ROOT"
        pytest tests/local/backend/integration/ -v --tb=short
        ;;
    backend)
        echo "Running all backend tests (unit + integration)..."
        cd "$PROJECT_ROOT"
        pytest tests/local/backend/ -v --tb=short
        ;;
    *)
        echo "Running all local tests..."
        cd "$PROJECT_ROOT"
        pytest tests/local/ -v --tb=short
        ;;
esac

echo ""
echo "✅ Local tests completed"
