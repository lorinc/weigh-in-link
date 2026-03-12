# Weigh-In Sprint - Infrastructure

This directory contains all infrastructure-as-code for deploying Weigh-In Sprint to Google Cloud Platform.

## Structure

```
infrastructure/
├── terraform/          # Terraform configurations
│   ├── main.tf        # Main infrastructure definition
│   ├── variables.tf   # Input variables
│   ├── outputs.tf     # Output values
│   ├── modules/       # Reusable Terraform modules
│   │   ├── cloud-run/
│   │   ├── cloud-sql/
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
    ├── backend.Dockerfile
    └── frontend.Dockerfile
```

## Prerequisites

- Google Cloud SDK installed
- Terraform >= 1.5.0
- GCP project created
- Required APIs enabled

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

## Cost Estimate

- **Staging:** ~$155/month
- **Production:** ~$590/month
- **Total:** ~$745/month

See `docs/SPRINT_0_INFRASTRUCTURE.md` for detailed specifications.
