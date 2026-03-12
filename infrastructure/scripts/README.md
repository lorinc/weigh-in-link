# Deployment Scripts

This directory contains improved deployment scripts based on lessons learned from initial deployment attempts.

## Scripts Overview

### `preflight-check.sh`
Pre-deployment validation script that checks all prerequisites before triggering expensive Cloud Build jobs.

**Usage:**
```bash
./preflight-check.sh staging
./preflight-check.sh production
```

**What it checks:**
- ✅ gcloud CLI installed and authenticated
- ✅ Correct GCP project configured
- ✅ Required APIs enabled
- ✅ Terraform state bucket exists
- ✅ Cloud Build IAM permissions
- ✅ Firestore database exists
- ✅ terraform.tfvars configuration
- ✅ Environment variables
- ✅ Existing Cloud Run services

**Exit codes:**
- `0` - All checks passed
- `1` - Critical errors found (must fix before deploying)

---

### `deploy.sh`
Improved deployment script with validation, health checks, and automatic rollback.

**Usage:**
```bash
# Deploy to staging
./deploy.sh staging

# Deploy to production (requires confirmation)
./deploy.sh production

# Dry run (show what would happen)
DRY_RUN=true ./deploy.sh staging

# Skip pre-flight checks (not recommended)
SKIP_PREFLIGHT=true ./deploy.sh staging
```

**Features:**
- Runs pre-flight checks automatically
- Saves previous revision for rollback
- Health checks with retries
- Smoke tests after deployment
- Automatic rollback on failure
- Gradual traffic shift for production
- Manual confirmation for production

**Environment variables:**
- `SKIP_PREFLIGHT` - Skip pre-flight checks (default: false)
- `DRY_RUN` - Show what would happen without making changes (default: false)

---

## Quick Start

### First Time Setup

1. **Make scripts executable:**
   ```bash
   chmod +x infrastructure/scripts/*.sh
   ```

2. **Run pre-flight check:**
   ```bash
   ./infrastructure/scripts/preflight-check.sh staging
   ```

3. **Fix any issues identified:**
   - Enable missing APIs
   - Create Terraform state bucket
   - Grant IAM permissions
   - Create Firestore database

4. **Deploy to staging:**
   ```bash
   ./infrastructure/scripts/deploy.sh staging
   ```

### Regular Deployment

```bash
# Deploy to staging
cd infrastructure/scripts
./deploy.sh staging

# Run UAT tests
cd ../../tests/uat
./run-uat.sh sprint-1

# Deploy to production
cd ../../infrastructure/scripts
./deploy.sh production
```

---

## Troubleshooting

### Pre-flight check fails

**Problem:** "No GCP project set"
```bash
# Solution: Set project
gcloud config set project YOUR_PROJECT_ID
```

**Problem:** "Required API not enabled"
```bash
# Solution: Enable API
gcloud services enable <api-name>
```

**Problem:** "State bucket does not exist"
```bash
# Solution: Create bucket
gsutil mb -p $PROJECT_ID -l europe-west1 gs://$PROJECT_ID-terraform-state-staging
gsutil versioning set on gs://$PROJECT_ID-terraform-state-staging
```

**Problem:** "Cloud Build missing IAM role"
```bash
# Solution: Grant permissions
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
CB_SA="$PROJECT_NUMBER@cloudbuild.gserviceaccount.com"
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CB_SA" \
  --role="roles/editor"
```

### Deployment fails

**Problem:** Health check fails
```bash
# Check service logs
gcloud run services logs read weighin-backend-staging --region=europe-west1 --limit=50

# Check service status
gcloud run services describe weighin-backend-staging --region=europe-west1
```

**Problem:** Automatic rollback doesn't work
```bash
# Manual rollback
gcloud run services update-traffic weighin-backend-staging \
  --region=europe-west1 \
  --to-revisions=<previous-revision>=100
```

**Problem:** Image not found
```bash
# Build image first
gcloud builds submit --tag gcr.io/$PROJECT_ID/weighin-backend:latest
```

---

## Best Practices

### 1. Always run pre-flight checks
Don't skip pre-flight checks unless you're absolutely sure everything is configured correctly.

### 2. Test in staging first
Never deploy directly to production without testing in staging.

### 3. Monitor deployments
Watch the deployment logs and health checks, don't just fire and forget.

### 4. Keep previous revisions
Don't delete old revisions immediately - keep them for quick rollback.

### 5. Use dry-run for testing
Test deployment scripts with `DRY_RUN=true` before making actual changes.

---

## Integration with CI/CD

These scripts are designed to work both:
- **Locally** - Run by developers for manual deployments
- **In CI/CD** - Called by GitHub Actions workflows

### GitHub Actions Integration

The scripts are used in these workflows:
- `.github/workflows/deploy-staging.yml` - Automatic staging deployment
- `.github/workflows/deploy-production.yml` - Manual production deployment

See `infrastructure/DEPLOYMENT_V2_IMPROVEMENTS.md` for full CI/CD documentation.

---

## Script Maintenance

### Adding new checks to preflight-check.sh

```bash
# Add new check section
echo ""
echo "N. Checking new feature..."
if <check-command>; then
    success "Check passed"
else
    error "Check failed"
    echo "  Fix with: <fix-command>"
fi
```

### Adding new steps to deploy.sh

```bash
# Add new step
echo -e "${BLUE}Step N: Doing something...${NC}"
<commands>
echo -e "${GREEN}✓ Step completed${NC}"
echo ""
```

---

## See Also

- `infrastructure/DEPLOYMENT_V2_IMPROVEMENTS.md` - Full documentation of improvements
- `infrastructure/cloudbuild/` - Cloud Build configurations
- `.github/workflows/` - GitHub Actions workflows
- `.DEPLOYMENT_LESSONS.md` - Original lessons learned
