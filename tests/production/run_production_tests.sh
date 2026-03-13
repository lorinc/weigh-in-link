#!/bin/bash
# Run smoke tests against production environment
#
# Usage:
#   export PRODUCTION_URL="https://weighin.link"
#   ./run_production_tests.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "=========================================="
echo "Running Production Smoke Tests"
echo "=========================================="
echo ""

# Check for required environment variables
if [ -z "$PRODUCTION_URL" ]; then
    echo "❌ ERROR: PRODUCTION_URL environment variable is required"
    echo ""
    echo "Example:"
    echo "  export PRODUCTION_URL=\"https://weighin.link\""
    echo "  ./run_production_tests.sh"
    exit 1
fi

echo "⚠️  WARNING: Running tests against PRODUCTION"
echo "Testing against: $PRODUCTION_URL"
echo ""
read -p "Are you sure you want to continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 0
fi

# Set GCP project for production
export GCP_PROJECT_ID="${GCP_PROJECT_ID:-weighin-link-prod}"

echo "Running non-destructive smoke tests..."
cd "$PROJECT_ROOT"
pytest tests/production/ -v --tb=short

echo ""
echo "✅ Production smoke tests completed"
