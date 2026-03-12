# Weigh-In Sprint - Infrastructure

**One-button deployment** via Cloud Build. Push to `main` → automatic deploy to staging.

See `QUICK_DEPLOY.md` for setup instructions.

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
- **Region:** europe-west1 (Belgium) - EU data residency + Gemini models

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

**For one-button deployment:** See `QUICK_DEPLOY.md`

**Manual deployment:**
```bash
# One-time setup
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

# Enable APIs (see QUICK_DEPLOY.md for full list)
gcloud services enable run.googleapis.com firestore.googleapis.com cloudbuild.googleapis.com

# Deploy via Cloud Build
gcloud builds submit --config=infrastructure/cloudbuild/cloudbuild-staging.yaml
```

Terraform runs automatically in the Cloud Build pipeline.

## CI/CD Pipeline

The Cloud Build pipeline automatically:
1. Installs Python dependencies
2. Runs linting (ruff)
3. Runs unit tests (pytest)
4. Runs security scans (pip-audit, Snyk)
5. Builds Docker image
6. Scans container for vulnerabilities
7. Deploys to staging
8. Runs health checks
9. (Manual approval for production)
10. Deploys to production with gradual rollout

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
- **Cloud Run (Backend):** $0/month (within free tier)
- **Firestore:** $0/month (within free tier)
- **Cloud Storage:** $0/month (within free tier)
- **Cloud Monitoring:** $0/month (basic metrics)
- **Cloud Build:** $0/month (120 free build-minutes/day)

**Total: $0/month** 🎉

**Note:** Frontend will be added in Sprint 2 (Next.js)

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
