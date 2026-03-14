#!/bin/bash
# Test dev-dashboard locally with Firestore emulator

set -e

echo "=========================================="
echo "Testing Dev Dashboard Locally"
echo "=========================================="
echo ""

# Check if Firestore emulator is running
if ! nc -z localhost 8080 2>/dev/null; then
    echo "❌ Firestore emulator not running on localhost:8080"
    echo ""
    echo "Start it with:"
    echo "  gcloud emulators firestore start --host-port=localhost:8080"
    echo ""
    exit 1
fi

# Set environment variables
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-test"

echo "✓ Firestore emulator detected"
echo "✓ Environment variables set"
echo ""

# Check if venv exists
if [ -d "../../venv" ]; then
    echo "✓ Using virtual environment"
    source ../../venv/bin/activate
fi

# Install dependencies if needed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

echo ""
echo "Starting dev-dashboard on http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""

# Run the dashboard
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
