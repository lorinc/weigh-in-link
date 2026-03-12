# One-Button Deployment Guide

This infrastructure is designed for **one-button deployment** via Cloud Build. Everything happens automatically when you push code.

## What Gets Deployed Automatically

When you push to `main` branch:
1. ✅ **Terraform applies infrastructure** (Firestore, service accounts, Cloud Run, monitoring)
2. ✅ **Backend builds** (linting, tests, security scans)
3. ✅ **Docker image builds and pushes**
4. ✅ **Backend deploys to Cloud Run**
5. ✅ **Health checks verify deployment**

**Total time:** ~5-7 minutes

## One-Time Setup (Do This Once)

### 1. Create GCP Project & Enable APIs

```bash
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable \
  run.googleapis.com \
  firestore.googleapis.com \
  storage-api.googleapis.com \
  secretmanager.googleapis.com \
  cloudbuild.googleapis.com \
  containerregistry.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com
```

### 2. Create Terraform State Buckets

```bash
# Staging
gsutil mb -p $PROJECT_ID -l europe-west1 gs://$PROJECT_ID-terraform-state-staging
gsutil versioning set on gs://$PROJECT_ID-terraform-state-staging

# Production
gsutil mb -p $PROJECT_ID -l europe-west1 gs://$PROJECT_ID-terraform-state-production
gsutil versioning set on gs://$PROJECT_ID-terraform-state-production
```

### 3. Configure Terraform Variables

```bash
# Staging
cd infrastructure/terraform/environments/staging
cp terraform.tfvars.example terraform.tfvars
# Edit: set project_id and alert_email

# Production
cd ../production
cp terraform.tfvars.example terraform.tfvars
# Edit: set project_id and alert_email
```

### 4. Grant Cloud Build Permissions

```bash
# Get Cloud Build service account
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
CB_SA="$PROJECT_NUMBER@cloudbuild.gserviceaccount.com"

# Grant permissions for Terraform
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CB_SA" \
  --role="roles/editor"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CB_SA" \
  --role="roles/iam.securityAdmin"
```

### 5. Set Up Cloud Build Triggers

```bash
# Staging: Auto-deploy on push to main
gcloud builds triggers create github \
  --repo-name=weighin.link \
  --repo-owner=your-github-username \
  --branch-pattern="^main$" \
  --build-config=infrastructure/cloudbuild/cloudbuild-staging.yaml

# Production: Manual trigger on tags
gcloud builds triggers create github \
  --repo-name=weighin.link \
  --repo-owner=your-github-username \
  --tag-pattern="^v[0-9]+\.[0-9]+\.[0-9]+$" \
  --build-config=infrastructure/cloudbuild/cloudbuild-production.yaml \
  --require-approval
```

## That's It! 🎉

Now every time you:
- **Push to `main`** → Automatic deploy to staging
- **Create a tag like `v1.0.0`** → Manual approval, then deploy to production

## What Terraform Manages

**Core Resources (auto-created/updated):**
- Firestore database (Native mode)
- Service account with IAM roles
- Cloud Run backend service
- Cloud Storage bucket
- Monitoring dashboards & alerts

**What's NOT in Terraform:**
- VPC/networking (using Cloud Run defaults - fast & reliable)
- Load balancers (not needed for POC scale)
- Cloud Armor (can add later if needed)

## Monitoring Your Deployment

```bash
# View build status
gcloud builds list --limit=5

# Get backend URL
gcloud run services describe weighin-backend-staging \
  --region=europe-west1 \
  --format='value(status.url)'

# View logs
gcloud run services logs read weighin-backend-staging --region=europe-west1

# Check Terraform state
cd infrastructure/terraform/environments/staging
terraform show
```

## Cost

**Expected:** $0/month (within free tier for 200 users/day)

Free tier limits:
- Cloud Run: 2M requests/month
- Firestore: 50K reads/day, 20K writes/day
- Cloud Build: 120 build-minutes/day

## Troubleshooting

**Build fails with "bucket not found":**
```bash
# Create the state bucket (step 2 above)
gsutil mb -p $PROJECT_ID -l us-central1 gs://$PROJECT_ID-terraform-state-staging
```

**Terraform fails with permission denied:**
```bash
# Grant Cloud Build permissions (step 4 above)
```

**Want to deploy manually?**
```bash
# Trigger staging build manually
gcloud builds submit --config=infrastructure/cloudbuild/cloudbuild-staging.yaml

# Trigger production build manually
gcloud builds submit --config=infrastructure/cloudbuild/cloudbuild-production.yaml
```

## Rollback

If something goes wrong:

```bash
# List Cloud Run revisions
gcloud run revisions list --service=weighin-backend-staging --region=europe-west1

# Rollback to previous revision
gcloud run services update-traffic weighin-backend-staging \
  --to-revisions=PREVIOUS_REVISION=100 \
  --region=europe-west1
```

## Next Steps

After first deployment:
1. Visit your backend URL (from terraform output)
2. Check `/health` endpoint
3. View monitoring dashboard (link in terraform output)
4. Start building Sprint 1 features!
