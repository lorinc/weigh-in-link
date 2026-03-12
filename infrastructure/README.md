# Weigh-In Sprint - Infrastructure

This directory contains all infrastructure-as-code for deploying Weigh-In Sprint to Google Cloud Platform.

## Tech Stack

**Backend:**
- Python 3.11+ with FastAPI
- Firestore (NoSQL database)
- Only 6 production dependencies

**Infrastructure:**
- Google Cloud Run (serverless containers)
- Firestore Native mode
- Cloud Storage + CDN
- Cloud Monitoring

**Why Python over Node.js?**
- 6 dependencies vs 400+
- Smaller containers (~100MB vs ~500MB)
- Faster builds
- Fewer security vulnerabilities
- Simpler maintenance

## Structure

```
infrastructure/
├── terraform/          # Terraform configurations
│   ├── main.tf        # Main infrastructure definition
│   ├── variables.tf   # Input variables
│   ├── outputs.tf     # Output values
│   ├── modules/       # Reusable Terraform modules
│   │   ├── cloud-run/
│   │   ├── networking/
│   │   └── monitoring/
│   └── environments/  # Environment-specific configs
│       ├── staging/
│       └── production/
├── cloudbuild/        # Cloud Build CI/CD pipelines
│   ├── cloudbuild.yaml
│   ├── cloudbuild-staging.yaml
│   └── cloudbuild-production.yaml
└── docker/            # Dockerfiles
    └── backend.Dockerfile  # Python container
```

## Prerequisites

- Google Cloud SDK installed
- Terraform >= 1.5.0
- GCP project created
- Required APIs enabled

## Why Dockerfiles for Managed Services?

Cloud Run is a **managed container service** - no VMs, but it runs your code in containers:
- You provide a Dockerfile
- Cloud Run builds and runs the container
- Auto-scales from 0 to N instances
- You only pay for actual usage (free tier for POC)

The Dockerfile is simple for Python - just install dependencies and run the app.

## Quick Start

### 1. Set up GCP Project

```bash
# Set project ID
export PROJECT_ID="weighin-sprint-prod"
gcloud config set project $PROJECT_ID

# Enable required APIs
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
  logging.googleapis.com
```

### 2. Deploy Infrastructure (Staging)

```bash
cd infrastructure/terraform/environments/staging
terraform init
terraform plan
terraform apply
```

### 3. Deploy Infrastructure (Production)

```bash
cd infrastructure/terraform/environments/production
terraform init
terraform plan
terraform apply
```

## CI/CD Pipeline

The Cloud Build pipeline automatically:
1. Installs dependencies
2. Runs linting
3. Runs unit tests
4. Runs security scans (npm audit, Snyk)
5. Builds Docker images
6. Scans containers for vulnerabilities
7. Deploys to staging
8. Runs smoke tests
9. (Manual approval for production)
10. Deploys to production

## Security

- All secrets stored in Secret Manager
- Container images scanned for vulnerabilities
- Dependabot monitors dependencies
- Cloud Armor protects against DDoS
- Private networking for database

## Monitoring

- Cloud Monitoring dashboards
- Uptime checks
- Error reporting
- Log aggregation
- Alert policies

## Cost Estimate (POC with ~200 users/day)

### Free Tier Architecture
- **Cloud Run (Backend + Frontend):** $0/month (within free tier)
- **Firestore:** $0/month (within free tier)
- **Cloud Storage:** $0/month (within free tier)
- **Cloud Monitoring:** $0/month (basic metrics)
- **Cloud Build:** $0/month (120 free build-minutes/day)

**Total: $0/month** 🎉

### Free Tier Limits
- **Cloud Run:** 2M requests/month, 360K GB-seconds/month
- **Firestore:** 50K reads/day, 20K writes/day, 1GB storage
- **Cloud Storage:** 5GB storage, 5K Class A operations/month
- **Cloud Build:** 120 build-minutes/day

**Your usage (200 users/day):**
- ~6K requests/month (Cloud Run)
- ~10K operations/day (Firestore)
- ~100MB storage (Firestore)
- ✅ Well within all free tier limits

### If You Exceed Free Tier
Once you grow beyond POC scale:
- Cloud Run: ~$0.10 per 1M requests
- Firestore: ~$0.18 per 100K reads
- Costs scale gradually with usage

See `docs/FIRESTORE_DATA_MODEL.md` for database architecture.
