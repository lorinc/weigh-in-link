#!/bin/bash
# Run tests against staging environment
#
# Usage:
#   export STAGING_URL="https://weighin-link-staging-xyz.run.app"
#   ./run_staging_tests.sh              # Run all staging tests
#   ./run_staging_tests.sh backend      # Run only backend tests
#   ./run_staging_tests.sh e2e          # Run only E2E tests

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "=========================================="
echo "Running Staging Environment Tests"
echo "=========================================="
echo ""

# Check for required environment variables
if [ -z "$STAGING_URL" ]; then
    echo "❌ ERROR: STAGING_URL environment variable is required"
    echo ""
    echo "Example:"
    echo "  export STAGING_URL=\"https://weighin-link-staging-xyz.run.app\""
    echo "  ./run_staging_tests.sh"
    exit 1
fi

echo "Testing against: $STAGING_URL"
echo ""

# Set GCP project for staging
export GCP_PROJECT_ID="${GCP_PROJECT_ID:-weighin-link-staging}"

# Determine which tests to run
TEST_PATH="${1:-all}"

case "$TEST_PATH" in
    backend)
        echo "Running backend API tests..."
        cd "$PROJECT_ROOT"
        pytest tests/staging/backend/ -v --tb=short
        ;;
    integration)
        echo "Running integration tests..."
        cd "$PROJECT_ROOT"
        pytest tests/staging/integration/ -v --tb=short
        ;;
    e2e)
        echo "Running E2E tests..."
        cd "$PROJECT_ROOT"
        pytest tests/staging/e2e/ -v --tb=short --headed
        ;;
    all)
        echo "Running all staging tests..."
        cd "$PROJECT_ROOT"
        pytest tests/staging/backend/ -v --tb=short
        pytest tests/staging/integration/ -v --tb=short
        pytest tests/staging/e2e/ -v --tb=short
        ;;
    *)
        echo "❌ ERROR: Unknown test type: $TEST_PATH"
        echo "Valid options: backend, integration, e2e, all"
        exit 1
        ;;
esac

echo ""
echo "✅ Staging tests completed"
