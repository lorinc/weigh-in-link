#!/bin/bash
# Open developer dashboard in browser via secure IAM proxy tunnel
# This script creates a secure tunnel and opens the dashboard in your default browser

set -e

REGION="europe-west1"
SERVICE_NAME="weighin-dev-dashboard"
LOCAL_PORT=8080

echo "=========================================="
echo "Opening Developer Dashboard"
echo "=========================================="
echo ""

# Check if gcloud is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &>/dev/null; then
    echo "❌ Not authenticated with gcloud"
    echo "Run: gcloud auth login"
    exit 1
fi

# Check if service exists
if ! gcloud run services describe $SERVICE_NAME --region=$REGION &>/dev/null; then
    echo "❌ Service '$SERVICE_NAME' not found in region $REGION"
    echo ""
    echo "Deploy it first:"
    echo "  cd src/dev-dashboard"
    echo "  ./deploy.sh"
    exit 1
fi

echo "✓ Service found: $SERVICE_NAME"
echo "✓ Creating secure IAM proxy tunnel on port $LOCAL_PORT"
echo ""
echo "Dashboard will open in your browser at: http://localhost:$LOCAL_PORT"
echo ""
echo "Press Ctrl+C to stop the tunnel"
echo ""

# Open browser after a short delay (in background)
(sleep 3 && xdg-open "http://localhost:$LOCAL_PORT" 2>/dev/null || open "http://localhost:$LOCAL_PORT" 2>/dev/null || echo "Please open: http://localhost:$LOCAL_PORT") &

# Start the proxy (this blocks until Ctrl+C)
gcloud run services proxy $SERVICE_NAME --port=$LOCAL_PORT --region=$REGION
