#!/bin/bash
set -e

echo "=========================================="
echo "Sprint 2 UAT Test Suite"
echo "=========================================="
echo ""

# Check if server is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Error: Backend server is not running on http://localhost:8000"
    echo "Please start the server with: cd src/backend && uvicorn main:app --reload"
    exit 1
fi

echo "✓ Backend server is running"
echo ""

# Install Playwright browsers if not already installed
if [ ! -d "$HOME/.cache/ms-playwright" ]; then
    echo "Installing Playwright browsers..."
    playwright install chromium
    echo ""
fi

# Run unit tests
echo "Running Sprint Lifecycle Unit Tests..."
echo "----------------------------------------"
pytest sprint_lifecycle.test.py -v
echo ""

# Run E2E tests
echo "Running Sprint Creation E2E Tests..."
echo "----------------------------------------"
pytest sprint_creation.e2e.py -v --headed --screenshot=only-on-failure --video=retain-on-failure
echo ""

echo "Running Admin Access E2E Tests..."
echo "----------------------------------------"
pytest admin_access.e2e.py -v --headed --screenshot=only-on-failure --video=retain-on-failure
echo ""

echo "=========================================="
echo "Sprint 2 UAT Complete"
echo "=========================================="
echo ""
echo "Test artifacts saved to:"
echo "  - Screenshots: test-results/"
echo "  - Videos: test-results/"
echo ""
