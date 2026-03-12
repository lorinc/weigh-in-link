#!/bin/bash
# Pre-flight validation script for deployment
# Catches common issues before triggering expensive Cloud Build jobs

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ENVIRONMENT=${1:-staging}
ERRORS=0
WARNINGS=0

echo "========================================="
echo "Pre-flight Deployment Check - ${ENVIRONMENT}"
echo "========================================="
echo ""

# Function to print error
error() {
    echo -e "${RED}✗ ERROR: $1${NC}"
    ERRORS=$((ERRORS + 1))
}

# Function to print warning
warning() {
    echo -e "${YELLOW}⚠ WARNING: $1${NC}"
    WARNINGS=$((WARNINGS + 1))
}

# Function to print success
success() {
    echo -e "${GREEN}✓ $1${NC}"
}

# 1. Verify gcloud is installed and authenticated
echo "1. Checking gcloud CLI..."
if ! command -v gcloud &> /dev/null; then
    error "gcloud CLI not found. Install from https://cloud.google.com/sdk/docs/install"
else
    ACCOUNT=$(gcloud config get-value account 2>/dev/null)
    if [ -z "$ACCOUNT" ]; then
        error "Not authenticated with gcloud. Run: gcloud auth login"
    else
        success "Authenticated as: $ACCOUNT"
    fi
fi

# 2. Verify project ID is set and correct
echo ""
echo "2. Checking GCP project configuration..."
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT_ID" ]; then
    error "No GCP project set. Run: gcloud config set project <project-id>"
else
    # Verify project exists and is accessible
    if gcloud projects describe "$PROJECT_ID" &>/dev/null; then
        PROJECT_NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
        success "Project ID: $PROJECT_ID (Number: $PROJECT_NUMBER)"
    else
        error "Cannot access project '$PROJECT_ID'. Check project ID and permissions."
    fi
fi

# Exit early if critical errors found
if [ $ERRORS -gt 0 ]; then
    echo ""
    echo -e "${RED}Critical errors found. Fix these before proceeding.${NC}"
    exit 1
fi

# 3. Check required APIs are enabled
echo ""
echo "3. Checking required GCP APIs..."
REQUIRED_APIS=(
    "run.googleapis.com"
    "firestore.googleapis.com"
    "cloudbuild.googleapis.com"
    "cloudresourcemanager.googleapis.com"
    "containerregistry.googleapis.com"
    "artifactregistry.googleapis.com"
)

for api in "${REQUIRED_APIS[@]}"; do
    if gcloud services list --enabled --filter="name:$api" --format="value(name)" 2>/dev/null | grep -q "$api"; then
        success "$api enabled"
    else
        error "$api NOT enabled. Enable with: gcloud services enable $api"
    fi
done

# 4. Check Terraform state bucket exists
echo ""
echo "4. Checking Terraform state bucket..."
STATE_BUCKET="${PROJECT_ID}-terraform-state-${ENVIRONMENT}"
if gsutil ls "gs://${STATE_BUCKET}" &>/dev/null; then
    # Check versioning is enabled
    VERSIONING=$(gsutil versioning get "gs://${STATE_BUCKET}" 2>/dev/null | grep "Enabled" || echo "")
    if [ -n "$VERSIONING" ]; then
        success "State bucket exists with versioning: gs://${STATE_BUCKET}"
    else
        warning "State bucket exists but versioning not enabled: gs://${STATE_BUCKET}"
    fi
else
    error "State bucket does not exist: gs://${STATE_BUCKET}"
    echo "  Create with: gsutil mb -p $PROJECT_ID -l europe-west1 gs://${STATE_BUCKET}"
    echo "  Enable versioning: gsutil versioning set on gs://${STATE_BUCKET}"
fi

# 5. Check Cloud Build service account permissions
echo ""
echo "5. Checking Cloud Build IAM permissions..."
CB_SA="${PROJECT_NUMBER}@cloudbuild.gserviceaccount.com"
REQUIRED_ROLES=(
    "roles/editor"
    "roles/iam.securityAdmin"
)

IAM_POLICY=$(gcloud projects get-iam-policy "$PROJECT_ID" --flatten="bindings[].members" --format="table(bindings.role)" --filter="bindings.members:serviceAccount:${CB_SA}" 2>/dev/null)

for role in "${REQUIRED_ROLES[@]}"; do
    if echo "$IAM_POLICY" | grep -q "$role"; then
        success "Cloud Build has $role"
    else
        error "Cloud Build missing $role"
        echo "  Grant with: gcloud projects add-iam-policy-binding $PROJECT_ID --member='serviceAccount:$CB_SA' --role='$role'"
    fi
done

# 6. Check Firestore database exists
echo ""
echo "6. Checking Firestore database..."
if gcloud firestore databases list --project="$PROJECT_ID" 2>/dev/null | grep -q "(default)"; then
    DB_LOCATION=$(gcloud firestore databases describe --database="(default)" --format="value(locationId)" 2>/dev/null)
    success "Firestore database exists in location: $DB_LOCATION"
else
    error "Firestore database does not exist"
    echo "  Create with: gcloud firestore databases create --location=europe-west1 --type=firestore-native --project=$PROJECT_ID"
fi

# 7. Check terraform.tfvars exists for environment
echo ""
echo "7. Checking Terraform configuration..."
# Get repository root (script is in infrastructure/scripts/)
REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TFVARS_PATH="${REPO_ROOT}/infrastructure/terraform/environments/${ENVIRONMENT}/terraform.tfvars"
if [ -f "$TFVARS_PATH" ]; then
    success "terraform.tfvars exists: infrastructure/terraform/environments/${ENVIRONMENT}/terraform.tfvars"
    # Check if it contains required variables
    if grep -q "project_id" "$TFVARS_PATH" && grep -q "alert_email" "$TFVARS_PATH"; then
        success "Required variables present in terraform.tfvars"
    else
        warning "terraform.tfvars may be missing required variables (project_id, alert_email)"
    fi
else
    error "terraform.tfvars not found: infrastructure/terraform/environments/${ENVIRONMENT}/terraform.tfvars"
fi

# 8. Check Docker is available (for local builds)
echo ""
echo "8. Checking Docker availability..."
if command -v docker &> /dev/null; then
    if docker info &>/dev/null; then
        success "Docker is running"
    else
        warning "Docker installed but not running"
    fi
else
    warning "Docker not installed (only needed for local builds)"
fi

# 9. Check environment variables
echo ""
echo "9. Checking environment variables..."
if [ -n "$GCP_PROJECT_ID" ]; then
    if [ "$GCP_PROJECT_ID" = "$PROJECT_ID" ]; then
        success "GCP_PROJECT_ID matches gcloud project: $GCP_PROJECT_ID"
    else
        warning "GCP_PROJECT_ID ($GCP_PROJECT_ID) differs from gcloud project ($PROJECT_ID)"
    fi
else
    warning "GCP_PROJECT_ID environment variable not set"
fi

# 10. Check for existing Cloud Run services
echo ""
echo "10. Checking existing Cloud Run services..."
SERVICE_NAME="weighin-backend-${ENVIRONMENT}"
if gcloud run services describe "$SERVICE_NAME" --region=europe-west1 --platform=managed &>/dev/null; then
    CURRENT_IMAGE=$(gcloud run services describe "$SERVICE_NAME" --region=europe-west1 --platform=managed --format="value(spec.template.spec.containers[0].image)" 2>/dev/null)
    success "Service exists: $SERVICE_NAME"
    echo "  Current image: $CURRENT_IMAGE"
else
    warning "Service does not exist yet: $SERVICE_NAME (will be created on first deployment)"
fi

# Summary
echo ""
echo "========================================="
echo "Pre-flight Check Summary"
echo "========================================="
if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed! Ready to deploy.${NC}"
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠ $WARNINGS warning(s) found. Review before deploying.${NC}"
    exit 0
else
    echo -e "${RED}✗ $ERRORS error(s) and $WARNINGS warning(s) found.${NC}"
    echo -e "${RED}Fix errors before deploying.${NC}"
    exit 1
fi
