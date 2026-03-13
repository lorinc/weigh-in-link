#!/bin/bash
# Pre-flight validation script for deployment and local development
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
echo "Pre-flight Check - ${ENVIRONMENT}"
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

# For local environment, run Python quality checks
if [ "$ENVIRONMENT" = "local" ]; then
    echo "Running local development quality checks..."
    echo ""
    
    # Get repository root
    REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
    BACKEND_DIR="${REPO_ROOT}/src/backend"
    
    # 1. Check Python is installed
    echo "1. Checking Python..."
    if ! command -v python3 &> /dev/null; then
        error "python3 not found. Install Python 3.11+"
    else
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        success "Python installed: $PYTHON_VERSION"
    fi
    
    # 2. Check pip is installed
    echo ""
    echo "2. Checking pip..."
    if ! command -v pip3 &> /dev/null; then
        error "pip3 not found"
    else
        success "pip3 installed"
    fi
    
    # 3. Check required Python packages
    echo ""
    echo "3. Checking Python dependencies..."
    REQUIRED_PACKAGES=("ruff" "pytest" "pytest-cov" "mypy" "bandit" "pip-audit")
    for package in "${REQUIRED_PACKAGES[@]}"; do
        if python3 -m pip show "$package" &>/dev/null; then
            VERSION=$(python3 -m pip show "$package" | grep "Version:" | cut -d' ' -f2)
            success "$package installed ($VERSION)"
        else
            error "$package not installed. Run: pip install $package"
        fi
    done
    
    # 4. Run ruff linting
    echo ""
    echo "4. Running ruff linting..."
    if cd "$BACKEND_DIR" && python3 -m ruff check . &>/dev/null; then
        success "Ruff linting passed"
    else
        error "Ruff linting failed. Run: cd src/backend && ruff check ."
    fi
    
    # 5. Run ruff formatting check
    echo ""
    echo "5. Checking code formatting..."
    if cd "$BACKEND_DIR" && python3 -m ruff format --check . &>/dev/null; then
        success "Code formatting correct"
    else
        error "Code formatting issues found. Run: cd src/backend && ruff format ."
    fi
    
    # 6. Run mypy type checking
    echo ""
    echo "6. Running type checking..."
    if cd "$BACKEND_DIR" && python3 -m mypy . &>/dev/null; then
        success "Type checking passed"
    else
        warning "Type checking found issues. Run: cd src/backend && mypy ."
    fi
    
    # 7. Check for debug code
    echo ""
    echo "7. Checking for debug code..."
    DEBUG_PYTHON=$(grep -r "print(\|pdb\|breakpoint(" "$BACKEND_DIR" --include="*.py" --exclude-dir="__pycache__" 2>/dev/null | grep -v "def " || true)
    DEBUG_JS=$(grep -r "console\.log\|debugger" "${REPO_ROOT}/public" --include="*.js" 2>/dev/null || true)
    
    if [ -z "$DEBUG_PYTHON" ] && [ -z "$DEBUG_JS" ]; then
        success "No debug code found"
    else
        if [ -n "$DEBUG_PYTHON" ]; then
            error "Python debug code found (print/pdb/breakpoint)"
            echo "$DEBUG_PYTHON" | head -5
        fi
        if [ -n "$DEBUG_JS" ]; then
            error "JavaScript debug code found (console.log/debugger)"
            echo "$DEBUG_JS" | head -5
        fi
    fi
    
    # 8. Run unit tests
    echo ""
    echo "8. Running unit tests..."
    if cd "$BACKEND_DIR" && python3 -m pytest tests/unit/ -v --tb=short &>/dev/null; then
        success "Unit tests passed"
    else
        error "Unit tests failed. Run: cd src/backend && pytest tests/unit/ -v"
    fi
    
    # 9. Run security audit
    echo ""
    echo "9. Running security audit..."
    if cd "$BACKEND_DIR" && python3 -m bandit -r . -ll &>/dev/null; then
        success "Security audit passed"
    else
        warning "Security issues found. Run: cd src/backend && bandit -r . -ll"
    fi
    
    # 10. Check dependency vulnerabilities
    echo ""
    echo "10. Checking dependency vulnerabilities..."
    if cd "$BACKEND_DIR" && python3 -m pip_audit &>/dev/null; then
        success "No known vulnerabilities in dependencies"
    else
        warning "Vulnerabilities found. Run: cd src/backend && pip-audit"
    fi
    
    # Summary for local
    echo ""
    echo "========================================="
    echo "Local Quality Check Summary"
    echo "========================================="
    if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
        echo -e "${GREEN}✓ All checks passed! Code is ready to commit.${NC}"
        exit 0
    elif [ $ERRORS -eq 0 ]; then
        echo -e "${YELLOW}⚠ $WARNINGS warning(s) found. Review before committing.${NC}"
        exit 0
    else
        echo -e "${RED}✗ $ERRORS error(s) and $WARNINGS warning(s) found.${NC}"
        echo -e "${RED}Fix errors before committing.${NC}"
        exit 1
    fi
fi

# For staging/production, run deployment checks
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
