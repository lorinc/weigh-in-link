# Weigh-In Sprint - Deployment Guide

This guide walks through deploying the Weigh-In Sprint infrastructure to Google Cloud Platform.

## Prerequisites

1. **Google Cloud SDK** installed and configured
   ```bash
   gcloud --version
   ```

2. **Terraform** >= 1.5.0 installed
   ```bash
   terraform --version
   ```

3. **GCP Project** created
   ```bash
   export PROJECT_ID="your-project-id"
   gcloud config set project $PROJECT_ID
   ```

4. **Billing** enabled on the project

5. **Required APIs** enabled (see below)

## Step 1: Enable Required APIs

```bash
gcloud services enable \
  run.googleapis.com \
  sql-component.googleapis.com \
  sqladmin.googleapis.com \
  firestore.googleapis.com \
  storage-api.googleapis.com \
  cloudscheduler.googleapis.com \
  cloudtasks.googleapis.com \
  secretmanager.googleapis.com \
  cloudbuild.googleapis.com \
  containerregistry.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com \
  compute.googleapis.com \
  servicenetworking.googleapis.com \
  aiplatform.googleapis.com
```

## Step 2: Create Terraform State Bucket

```bash
# For staging
gsutil mb -p $PROJECT_ID -l us-central1 gs://weighin-terraform-state-staging

# For production
gsutil mb -p $PROJECT_ID -l us-central1 gs://weighin-terraform-state-production

# Enable versioning
gsutil versioning set on gs://weighin-terraform-state-staging
gsutil versioning set on gs://weighin-terraform-state-production
```

## Step 3: Configure Terraform Variables

### Staging Environment

```bash
cd infrastructure/terraform/environments/staging
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:
```hcl
project_id  = "your-staging-project-id"
alert_email = "your-email@example.com"
```

### Production Environment

```bash
cd infrastructure/terraform/environments/production
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:
```hcl
project_id  = "your-production-project-id"
alert_email = "your-email@example.com"
```

## Step 4: Deploy Infrastructure

### Deploy to Staging

```bash
cd infrastructure/terraform/environments/staging

# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the infrastructure
terraform apply
```

This will create:
- Firestore database (Native mode)
- Cloud Run services (backend and frontend)
- Cloud Storage bucket for static assets
- VPC network (minimal configuration)
- Monitoring dashboards and alerts
- Service accounts with appropriate permissions

**Expected time:** 3-5 minutes

**Cost:** $0/month (within free tier for POC usage)

### Deploy to Production

```bash
cd infrastructure/terraform/environments/production

# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the infrastructure
terraform apply
```

This will create:
- Firestore database (Native mode)
- Cloud Run services (backend and frontend)
- Cloud Storage bucket for static assets
- VPC network (minimal configuration)
- Monitoring dashboards and alerts
- Service accounts with appropriate permissions

**Expected time:** 3-5 minutes

**Cost:** $0/month (within free tier for POC usage)

**Note:** Production uses same architecture as staging. For POC scale (~200 users/day), both environments stay within free tier.

## Step 5: Configure Cloud Build

### Set up Build Triggers

```bash
# Create trigger for staging deployments
gcloud builds triggers create github \
  --repo-name=weighin.link \
  --repo-owner=your-github-username \
  --branch-pattern="^main$" \
  --build-config=infrastructure/cloudbuild/cloudbuild-staging.yaml \
  --substitutions=_SNYK_TOKEN="your-snyk-token"

# Create trigger for production deployments (manual approval)
gcloud builds triggers create github \
  --repo-name=weighin.link \
  --repo-owner=your-github-username \
  --tag-pattern="^v[0-9]+\.[0-9]+\.[0-9]+$" \
  --build-config=infrastructure/cloudbuild/cloudbuild-production.yaml \
  --require-approval
```

### Configure Secrets

```bash
# Store Snyk token in Secret Manager
echo -n "your-snyk-token" | gcloud secrets create snyk-token --data-file=-

# Grant Cloud Build access to secrets
gcloud secrets add-iam-policy-binding snyk-token \
  --member="serviceAccount:PROJECT_NUMBER@cloudbuild.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

## Step 6: Initial Deployment

### Build and Push Initial Images

```bash
# Build backend image
cd src/backend
gcloud builds submit \
  --tag gcr.io/$PROJECT_ID/weighin-backend:latest \
  -f ../../infrastructure/docker/backend.Dockerfile \
  ../..

# Build frontend image
cd ../frontend
gcloud builds submit \
  --tag gcr.io/$PROJECT_ID/weighin-frontend:latest \
  -f ../../infrastructure/docker/frontend.Dockerfile \
  ../..
```

### Deploy to Cloud Run

The Terraform configuration will automatically deploy the latest images to Cloud Run.

## Step 7: Verify Deployment

### Check Cloud Run Services

```bash
# List services
gcloud run services list --platform=managed --region=us-central1

# Get backend URL
gcloud run services describe weighin-backend-staging \
  --platform=managed \
  --region=us-central1 \
  --format='value(status.url)'

# Get frontend URL
gcloud run services describe weighin-frontend-staging \
  --platform=managed \
  --region=us-central1 \
  --format='value(status.url)'
```

### Test Health Endpoints

```bash
# Test backend health
curl https://weighin-backend-staging-XXXXX.run.app/health

# Expected response: {"status": "ok"}
```

### Check Database

```bash
# List Cloud SQL instances
gcloud sql instances list

# Get instance details
gcloud sql instances describe weighin-db-staging
```

### View Monitoring Dashboard

```bash
# Get dashboard URL from Terraform output
cd infrastructure/terraform/environments/staging
terraform output monitoring_dashboard_url
```

## Step 8: Run UAT Tests

```bash
cd tests/uat/sprint-0

# Install dependencies
npm install

# Set environment variables
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
export ENVIRONMENT="staging"

# Run tests
npm test

# Expected output: All tests passing
```

## Troubleshooting

### Terraform Apply Fails

**Issue:** VPC peering connection fails
```
Error: Error waiting for Create Service Networking Connection
```

**Solution:** Wait a few minutes and retry. Service networking can take time to propagate.

### Firestore Connection Issues

**Issue:** Backend cannot connect to Firestore
```
Error: Permission denied
```

**Solution:** 
1. Verify service account has `datastore.user` role
2. Check Firestore database is created
3. Verify FIRESTORE_PROJECT environment variable is set

### Cloud Build Fails

**Issue:** Security scan fails with vulnerabilities
```
Error: High severity vulnerabilities found
```

**Solution:**
1. Update dependencies: `npm audit fix`
2. Review and update package versions
3. Re-run build

### Monitoring Alerts Not Working

**Issue:** No alerts received
```
Alert policy exists but no notifications
```

**Solution:**
1. Verify notification channel email is correct
2. Check spam folder
3. Verify alert policy is enabled

## Rollback Procedure

### Rollback Cloud Run Deployment

```bash
# List revisions
gcloud run revisions list \
  --service=weighin-backend-staging \
  --platform=managed \
  --region=us-central1

# Rollback to previous revision
gcloud run services update-traffic weighin-backend-staging \
  --to-revisions=REVISION_NAME=100 \
  --platform=managed \
  --region=us-central1
```

### Rollback Terraform Changes

```bash
cd infrastructure/terraform/environments/staging

# Revert to previous state
terraform state pull > backup.tfstate
terraform apply -var-file=previous.tfvars
```

## Disaster Recovery

### Firestore Backup

```bash
# Export Firestore data
gcloud firestore export gs://weighin-backups-staging/$(date +%Y%m%d)

# Schedule automated daily backups
gcloud scheduler jobs create app-engine export-firestore \
  --schedule="0 2 * * *" \
  --uri="https://firestore.googleapis.com/v1/projects/$PROJECT_ID/databases/(default):exportDocuments" \
  --http-method=POST \
  --message-body='{"outputUriPrefix":"gs://weighin-backups-staging"}'
```

### Restore from Backup

```bash
# Import Firestore data
gcloud firestore import gs://weighin-backups-staging/BACKUP_DATE

# Note: This will overwrite existing data
```

### Multi-Region Replication

Firestore automatically replicates data across multiple zones within a region. For true multi-region:
- Upgrade to Firestore multi-region location (e.g., `nam5` for North America)
- This is still within free tier
- Provides automatic failover

## Cost Monitoring

### View Current Costs

```bash
# View billing for project
gcloud billing accounts list
gcloud billing projects describe $PROJECT_ID

# View cost breakdown in console
open "https://console.cloud.google.com/billing/reports?project=$PROJECT_ID"
```

### Set Budget Alerts

```bash
# Create budget alert (set to $10 to catch any unexpected charges)
gcloud billing budgets create \
  --billing-account=BILLING_ACCOUNT_ID \
  --display-name="Weigh-In Sprint Budget" \
  --budget-amount=10 \
  --threshold-rule=percent=50 \
  --threshold-rule=percent=90 \
  --threshold-rule=percent=100
```

**Note:** For POC usage (~200 users/day), you should stay at $0/month within free tier. Any charges indicate you've exceeded free tier limits.

## Next Steps

After successful deployment:

1. ✅ Verify all UAT tests pass
2. ✅ Configure custom domain (optional)
3. ✅ Set up SSL certificates
4. ✅ Configure CDN for production
5. ✅ Review monitoring dashboards
6. ✅ Test alert notifications
7. ✅ Document runbooks for common operations
8. ✅ Begin Sprint 1 development

## Support

For issues or questions:
- Review logs: `gcloud logging read`
- Check monitoring: Cloud Console > Monitoring
- Review Terraform state: `terraform show`
- Consult documentation: `docs/SPRINT_0_INFRASTRUCTURE.md`
