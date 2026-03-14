#!/bin/bash
# Deploy developer dashboard as separate Cloud Run service
# Protected by IAM - only accessible to authorized users

set -e

REGION="europe-west1"
SERVICE_NAME="weighin-dev-dashboard"

# Get project ID from gcloud config
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT_ID" ]; then
    echo "Error: No GCP project set. Run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

export GCP_PROJECT_ID="$PROJECT_ID"

echo "=========================================="
echo "Deploying Developer Dashboard"
echo "=========================================="
echo ""
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo "Service: $SERVICE_NAME"
echo ""

# Build and deploy
gcloud run deploy $SERVICE_NAME \
  --source=. \
  --region=$REGION \
  --platform=managed \
  --no-allow-unauthenticated \
  --set-env-vars="GCP_PROJECT_ID=${PROJECT_ID}" \
  --min-instances=0 \
  --max-instances=1 \
  --memory=256Mi \
  --cpu=1 \
  --timeout=60s

echo ""
echo "✅ Deployment complete!"
echo ""
echo "=========================================="
echo "Access Instructions"
echo "=========================================="
echo ""
echo "Option 1: Local proxy (recommended)"
echo "  gcloud run services proxy $SERVICE_NAME --port=8080 --region=$REGION"
echo "  Then open: http://localhost:8080"
echo ""
echo "Option 2: Authenticated URL"
echo "  URL=\$(gcloud run services describe $SERVICE_NAME --region=$REGION --format='value(status.url)')"
echo "  TOKEN=\$(gcloud auth print-identity-token)"
echo "  curl -H \"Authorization: Bearer \$TOKEN\" \$URL"
echo ""
echo "Grant access to other users:"
echo "  gcloud run services add-iam-policy-binding $SERVICE_NAME \\"
echo "    --region=$REGION \\"
echo "    --member='user:email@example.com' \\"
echo "    --role='roles/run.invoker'"
echo ""
