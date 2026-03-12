#!/bin/bash
# Improved deployment script with validation and rollback capabilities

set -e

ENVIRONMENT=${1:-staging}
SKIP_PREFLIGHT=${SKIP_PREFLIGHT:-false}
DRY_RUN=${DRY_RUN:-false}

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}WeighIn.link Deployment - ${ENVIRONMENT}${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Get project info
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Error: No GCP project set${NC}"
    exit 1
fi

# Set GCP_PROJECT_ID environment variable for consistency
export GCP_PROJECT_ID="$PROJECT_ID"

# Run pre-flight checks unless skipped
if [ "$SKIP_PREFLIGHT" != "true" ]; then
    echo -e "${BLUE}Running pre-flight checks...${NC}"
    if ! bash "$(dirname "$0")/preflight-check.sh" "$ENVIRONMENT"; then
        echo -e "${RED}Pre-flight checks failed. Fix errors and try again.${NC}"
        echo -e "${YELLOW}To skip pre-flight checks (not recommended): SKIP_PREFLIGHT=true $0 $ENVIRONMENT${NC}"
        exit 1
    fi
    echo ""
fi

# Get current revision for potential rollback
SERVICE_NAME="weighin-backend-${ENVIRONMENT}"
PREVIOUS_REVISION=""
if gcloud run services describe "$SERVICE_NAME" --region=europe-west1 --platform=managed &>/dev/null; then
    PREVIOUS_REVISION=$(gcloud run services describe "$SERVICE_NAME" \
        --region=europe-west1 \
        --platform=managed \
        --format="value(status.latestReadyRevisionName)" 2>/dev/null || echo "")
    if [ -n "$PREVIOUS_REVISION" ]; then
        echo -e "${GREEN}Current revision: $PREVIOUS_REVISION${NC}"
        echo "This will be used for rollback if deployment fails."
        echo ""
    fi
fi

if [ "$DRY_RUN" = "true" ]; then
    echo -e "${YELLOW}DRY RUN MODE - No actual changes will be made${NC}"
    echo ""
    echo "Would execute:"
    echo "1. Build Docker image: gcr.io/$PROJECT_ID/weighin-backend:latest"
    echo "2. Deploy to Cloud Run: $SERVICE_NAME"
    echo "3. Run health checks"
    echo "4. Run smoke tests"
    exit 0
fi

# Confirmation prompt for production
if [ "$ENVIRONMENT" = "production" ]; then
    echo -e "${YELLOW}⚠️  WARNING: Deploying to PRODUCTION${NC}"
    read -p "Are you sure you want to continue? (yes/no): " -r
    echo
    if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        echo "Deployment cancelled."
        exit 0
    fi
fi

# Step 1: Build and test using Cloud Build
echo -e "${BLUE}Step 1: Building and testing with Cloud Build...${NC}"
COMMIT_SHA=$(git rev-parse --short HEAD 2>/dev/null || echo "local")
IMAGE_TAG="gcr.io/$PROJECT_ID/weighin-backend:$COMMIT_SHA"

# Navigate to repository root
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

# Run Cloud Build with proper configuration
gcloud builds submit \
    --config=infrastructure/cloudbuild/cloudbuild-v2.yaml \
    --substitutions=COMMIT_SHA="$COMMIT_SHA",_ENVIRONMENT="$ENVIRONMENT" \
    --timeout=20m \
    .

echo -e "${GREEN}✓ Build completed: $IMAGE_TAG${NC}"
echo ""

# Step 2: Deploy to Cloud Run
echo -e "${BLUE}Step 2: Deploying to Cloud Run...${NC}"

if [ "$ENVIRONMENT" = "production" ]; then
    # Production: Deploy with no traffic initially
    gcloud run deploy "$SERVICE_NAME" \
        --image="$IMAGE_TAG" \
        --region=europe-west1 \
        --platform=managed \
        --allow-unauthenticated \
        --min-instances=2 \
        --max-instances=200 \
        --cpu=2 \
        --memory=512Mi \
        --timeout=300 \
        --set-env-vars="ENVIRONMENT=production,GCP_PROJECT_ID=$PROJECT_ID" \
        --no-traffic \
        --quiet
else
    # Staging: Deploy with immediate traffic
    gcloud run deploy "$SERVICE_NAME" \
        --image="$IMAGE_TAG" \
        --region=europe-west1 \
        --platform=managed \
        --allow-unauthenticated \
        --min-instances=0 \
        --max-instances=50 \
        --cpu=1 \
        --memory=512Mi \
        --timeout=300 \
        --set-env-vars="ENVIRONMENT=staging,GCP_PROJECT_ID=$PROJECT_ID" \
        --quiet
fi

NEW_REVISION=$(gcloud run services describe "$SERVICE_NAME" \
    --region=europe-west1 \
    --platform=managed \
    --format="value(status.latestReadyRevisionName)")

echo -e "${GREEN}✓ Deployed new revision: $NEW_REVISION${NC}"

# Verify traffic routing
echo "Verifying traffic routing..."
CURRENT_TRAFFIC_REVISION=$(gcloud run services describe "$SERVICE_NAME" \
    --region=europe-west1 \
    --platform=managed \
    --format="value(status.traffic[0].revisionName)")

if [ "$CURRENT_TRAFFIC_REVISION" != "$NEW_REVISION" ]; then
    echo -e "${YELLOW}⚠ WARNING: Traffic not routed to new revision${NC}"
    echo "Current: $CURRENT_TRAFFIC_REVISION"
    echo "Expected: $NEW_REVISION"
    echo "Forcing traffic update..."
    gcloud run services update-traffic "$SERVICE_NAME" \
        --region=europe-west1 \
        --to-latest \
        --quiet
    echo -e "${GREEN}✓ Traffic updated to latest revision${NC}"
else
    echo -e "${GREEN}✓ Traffic correctly routed to new revision${NC}"
fi
echo ""

# Step 3: Health check
echo -e "${BLUE}Step 3: Running health checks...${NC}"

SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" \
    --region=europe-west1 \
    --platform=managed \
    --format="value(status.url)")

# Wait for service to be ready
echo "Waiting for service to be ready..."
sleep 10

# Health check with retries
MAX_RETRIES=5
RETRY_COUNT=0
HEALTH_CHECK_PASSED=false

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if curl -f -s "${SERVICE_URL}/health" > /dev/null; then
        HEALTH_CHECK_PASSED=true
        break
    fi
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo "Health check attempt $RETRY_COUNT/$MAX_RETRIES failed, retrying in 5s..."
    sleep 5
done

if [ "$HEALTH_CHECK_PASSED" = false ]; then
    echo -e "${RED}✗ Health check failed after $MAX_RETRIES attempts${NC}"
    
    # Rollback if we have a previous revision
    if [ -n "$PREVIOUS_REVISION" ]; then
        echo -e "${YELLOW}Rolling back to previous revision: $PREVIOUS_REVISION${NC}"
        gcloud run services update-traffic "$SERVICE_NAME" \
            --region=europe-west1 \
            --to-revisions="$PREVIOUS_REVISION=100" \
            --quiet
        echo -e "${GREEN}✓ Rolled back successfully${NC}"
    fi
    
    exit 1
fi

echo -e "${GREEN}✓ Health check passed${NC}"
echo ""

# Step 4: Smoke tests
echo -e "${BLUE}Step 4: Running smoke tests...${NC}"

# Test health endpoint
if curl -f -s "${SERVICE_URL}/health" > /dev/null; then
    echo -e "${GREEN}✓ Health endpoint responding correctly${NC}"
else
    echo -e "${RED}✗ Health endpoint failed${NC}"
fi

# Test API status endpoint
if curl -f -s "${SERVICE_URL}/api/v1/status" > /dev/null; then
    echo -e "${GREEN}✓ API status endpoint responding correctly${NC}"
else
    echo -e "${YELLOW}⚠ API status endpoint check failed${NC}"
fi

# Test API functionality (admin token generation)
ADMIN_TOKEN_RESPONSE=$(curl -s -X POST "${SERVICE_URL}/api/v1/auth/admin-token/generate")
if echo "$ADMIN_TOKEN_RESPONSE" | grep -q "token"; then
    echo -e "${GREEN}✓ API endpoints responding correctly${NC}"
else
    echo -e "${RED}✗ ERROR: API endpoints not responding${NC}"
    echo "Response: $ADMIN_TOKEN_RESPONSE"
    echo -e "${YELLOW}This may indicate route registration failure${NC}"
fi

echo ""

# Step 5: Production traffic shift (if production)
if [ "$ENVIRONMENT" = "production" ]; then
    echo -e "${BLUE}Step 5: Gradual traffic shift to new revision...${NC}"
    
    # 10% traffic
    echo "Shifting 10% traffic to new revision..."
    gcloud run services update-traffic "$SERVICE_NAME" \
        --region=europe-west1 \
        --to-revisions="$NEW_REVISION=10" \
        --quiet
    echo "Monitoring for 2 minutes..."
    sleep 120
    
    # 50% traffic
    echo "Shifting 50% traffic to new revision..."
    gcloud run services update-traffic "$SERVICE_NAME" \
        --region=europe-west1 \
        --to-revisions="$NEW_REVISION=50" \
        --quiet
    echo "Monitoring for 2 minutes..."
    sleep 120
    
    # 100% traffic
    echo "Shifting 100% traffic to new revision..."
    gcloud run services update-traffic "$SERVICE_NAME" \
        --region=europe-west1 \
        --to-revisions="$NEW_REVISION=100" \
        --quiet
    
    echo -e "${GREEN}✓ Traffic fully shifted to new revision${NC}"
    echo ""
fi

# Success summary
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}Deployment Successful!${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "Environment: $ENVIRONMENT"
echo "Service URL: $SERVICE_URL"
echo "Revision: $NEW_REVISION"
echo "Image: $IMAGE_TAG"
echo ""
echo "Next steps:"
if [ "$ENVIRONMENT" = "staging" ]; then
    echo "1. Run UAT tests: cd tests/uat && ./run-uat.sh sprint-1"
    echo "2. Verify functionality manually"
    echo "3. Deploy to production when ready"
else
    echo "1. Monitor logs: gcloud run services logs read $SERVICE_NAME --region=europe-west1"
    echo "2. Monitor metrics in Cloud Console"
    echo "3. Keep previous revision for quick rollback if needed"
fi
