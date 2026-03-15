# Deployment

## GCP Project Setup

### Prerequisites
- Google Cloud SDK installed
- GCP project created
- Billing account linked
- Required APIs enabled:
  - Cloud Run API
  - Cloud Build API
  - Firestore API
  - Secret Manager API
  - Cloud Storage API
  - Vertex AI API

### Initial Setup Steps

1. **Create GCP Project**
```bash
gcloud projects create weighin-link-prod --name="Weigh-In Sprint Production"
gcloud config set project weighin-link-prod
```

2. **Enable Required APIs**
```bash
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable firestore.googleapis.com
gcloud services enable secretmanager.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable aiplatform.googleapis.com
```

3. **Create Firestore Database**
```bash
gcloud firestore databases create --region=europe-west1
```

4. **Configure Service Account**
```bash
gcloud iam service-accounts create weighin-backend \
  --display-name="Weigh-In Backend Service Account"

gcloud projects add-iam-policy-binding weighin-link-prod \
  --member="serviceAccount:weighin-backend@weighin-link-prod.iam.gserviceaccount.com" \
  --role="roles/datastore.user"
```

## Environment Configuration

### Development
- **Purpose:** Local development
- **Database:** Firestore emulator (localhost:8080)
- **Backend:** Local uvicorn server
- **URL:** http://localhost:8000

**Setup:**
```bash
# Terminal 1: Start Firestore emulator
gcloud emulators firestore start --host-port=localhost:8080

# Terminal 2: Start backend
cd src/backend
export FIRESTORE_EMULATOR_HOST="localhost:8080"
export GCP_PROJECT_ID="weighin-link-dev"
export BASE_URL="http://localhost:8000"
uvicorn main:app --reload
```

### Staging
- **Purpose:** Pre-production testing
- **Database:** Firestore (staging instance)
- **Backend:** Cloud Run (staging)
- **Service Name:** `weighin-backend-staging`
- **URL:** https://weighin-backend-staging-[hash].europe-west1.run.app
- **Region:** europe-west1

**Deploy:**
```bash
./infrastructure/scripts/deploy.sh staging
```

### Production
- **Purpose:** Live production environment
- **Database:** Firestore (production instance)
- **Backend:** Cloud Run (production)
- **Service Name:** `weighin-backend`
- **URL:** https://weighin.link
- **Region:** europe-west1

**Deploy:**
```bash
./infrastructure/scripts/deploy.sh production
```

## Deploy Commands

### Manual Deployment

**Deploy to Staging:**
```bash
cd infrastructure/scripts
./deploy.sh staging
```

**Deploy to Production:**
```bash
cd infrastructure/scripts
./deploy.sh production
```

### Automated Deployment (GitHub Actions)

**Staging:**
- Triggered on merge to `main` branch
- Runs tests before deployment
- Deploys to staging environment
- Runs E2E tests on staging

**Production:**
- Manual approval required after staging tests pass
- Gradual rollout (10% → 50% → 100%)
- Automated rollback on errors
- Smoke tests before traffic shift

## Firestore Setup

### Deploy Security Rules
```bash
firebase deploy --only firestore:rules
```

### Deploy Indexes
```bash
firebase deploy --only firestore:indexes
```

### Manual Index Creation
```bash
gcloud firestore indexes composite create \
  --collection-group=topics \
  --field-config field-path=is_archived,order=ASCENDING \
  --field-config field-path=support_count,order=DESCENDING
```

## Secret Management

### Create Secrets
```bash
# JWT secret
echo -n "your-secret-key" | gcloud secrets create jwt-secret-key --data-file=-

# Admin token salt
echo -n "12" | gcloud secrets create admin-token-salt-rounds --data-file=-
```

### Grant Access to Service Account
```bash
gcloud secrets add-iam-policy-binding jwt-secret-key \
  --member="serviceAccount:weighin-backend@weighin-link-prod.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### List Secrets
```bash
gcloud secrets list
```

## Cloud Run Configuration

### Deploy Backend
```bash
gcloud run deploy weighin-backend \
  --source=./src/backend \
  --region=europe-west1 \
  --platform=managed \
  --allow-unauthenticated \
  --service-account=weighin-backend@weighin-link-prod.iam.gserviceaccount.com \
  --set-env-vars="GCP_PROJECT_ID=weighin-link-prod,ENVIRONMENT=production" \
  --min-instances=1 \
  --max-instances=100 \
  --memory=512Mi \
  --cpu=1 \
  --timeout=60s
```

### Update Environment Variables
```bash
gcloud run services update weighin-backend \
  --region=europe-west1 \
  --set-env-vars="BASE_URL=https://weighin.link"
```

### View Service Details
```bash
# Staging
gcloud run services describe weighin-backend-staging --region=europe-west1

# Production
gcloud run services describe weighin-backend --region=europe-west1
```

## Cloud Scheduler Setup

### Create Cron Job for Sprint State Updates
```bash
gcloud scheduler jobs create http update-sprint-states \
  --schedule="0 * * * *" \
  --uri="https://weighin-backend-[hash].run.app/cron/update-sprint-states" \
  --http-method=POST \
  --oidc-service-account-email=weighin-backend@weighin-link-prod.iam.gserviceaccount.com \
  --location=europe-west1
```

## Monitoring Setup

### Create Uptime Check
```bash
gcloud monitoring uptime-checks create weighin-backend-health \
  --display-name="Backend Health Check" \
  --resource-type=uptime-url \
  --monitored-resource=url="https://weighin.link/health" \
  --check-interval=60s
```

### Create Alert Policy
```bash
gcloud alpha monitoring policies create \
  --notification-channels=[CHANNEL_ID] \
  --display-name="High Error Rate" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=0.05 \
  --condition-threshold-duration=300s
```

### View Logs
```bash
# Real-time logs
gcloud run services logs tail weighin-backend --region=europe-west1

# Filter by severity
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR" --limit=50
```

## Backup and Restore

### Export Firestore Data
```bash
gcloud firestore export gs://weighin-backups/$(date +%Y%m%d) \
  --collection-ids=sprints
```

### Import Firestore Data
```bash
gcloud firestore import gs://weighin-backups/20260314
```

### Automated Backups
Configure Cloud Scheduler to run daily exports:
```bash
gcloud scheduler jobs create http firestore-backup \
  --schedule="0 2 * * *" \
  --uri="https://firestore.googleapis.com/v1/projects/weighin-link-prod/databases/(default):exportDocuments" \
  --http-method=POST \
  --message-body='{"outputUriPrefix":"gs://weighin-backups"}' \
  --oauth-service-account-email=weighin-backend@weighin-link-prod.iam.gserviceaccount.com \
  --location=europe-west1
```

## Disaster Recovery

### Failover Procedure
Firestore handles regional failover automatically:
1. Firestore detects region failure
2. Traffic automatically routes to healthy region
3. No data loss due to multi-region replication
4. Cloud Run instances continue serving from any region

### Manual Recovery
If manual recovery is needed:
```bash
# 1. Identify backup timestamp
gsutil ls gs://weighin-backups/

# 2. Import from backup
gcloud firestore import gs://weighin-backups/[TIMESTAMP]

# 3. Verify data integrity
# Run integration tests

# 4. Update application if needed
./infrastructure/scripts/deploy.sh production
```

## Cost Monitoring

### Budget Alerts
- **Monthly Budget:** 10 EUR
- **Alert Thresholds:** 25%, 50%, 100% forecasted
- **Notification:** Email alerts

### View Current Costs
```bash
gcloud billing accounts list
gcloud billing projects describe weighin-link-prod
```

### Cost Optimization
- Cloud Run min instances = 1 (staging: 0)
- Cache LLM embeddings in Firestore
- Use Cloud CDN for static assets
- Archive old sprints to Cloud Storage
- Leverage Firestore free tier (50K reads/day, 20K writes/day)

## Security Configuration

### Cloud Armor (WAF)
```bash
gcloud compute security-policies create weighin-waf \
  --description="WAF for Weigh-In Sprint"

gcloud compute security-policies rules create 1000 \
  --security-policy=weighin-waf \
  --expression="origin.region_code == 'CN'" \
  --action=deny-403

gcloud compute security-policies rules create 2000 \
  --security-policy=weighin-waf \
  --expression="evaluatePreconfiguredExpr('xss-stable')" \
  --action=deny-403
```

### Rate Limiting
Configure in Cloud Armor:
- 100 requests/minute per IP
- 1000 requests/hour per IP
- Custom rules for API endpoints

## Troubleshooting

### Service Not Starting
```bash
# Check logs
gcloud run services logs tail weighin-backend --region=europe-west1

# Check service status
gcloud run services describe weighin-backend --region=europe-west1
```

### Database Connection Issues
```bash
# Verify Firestore is accessible
gcloud firestore databases describe --database=(default)

# Check service account permissions
gcloud projects get-iam-policy weighin-link-prod
```

### High Latency
```bash
# Check Cloud Run metrics
gcloud monitoring time-series list \
  --filter='metric.type="run.googleapis.com/request_latencies"'

# Check Firestore metrics
gcloud monitoring time-series list \
  --filter='metric.type="firestore.googleapis.com/document/read_count"'
```

## Rollback Procedure

### Rollback to Previous Revision
```bash
# List revisions (staging)
gcloud run revisions list --service=weighin-backend-staging --region=europe-west1

# List revisions (production)
gcloud run revisions list --service=weighin-backend --region=europe-west1

# Rollback to specific revision (replace SERVICE_NAME with weighin-backend-staging or weighin-backend)
gcloud run services update-traffic SERVICE_NAME \
  --region=europe-west1 \
  --to-revisions=[REVISION_NAME]=100
```

### Emergency Rollback
```bash
# Immediate rollback to previous stable version (staging)
gcloud run services update-traffic weighin-backend-staging \
  --region=europe-west1 \
  --to-latest=false \
  --to-revisions=weighin-backend-staging-[PREVIOUS_REVISION]=100

# Immediate rollback to previous stable version (production)
gcloud run services update-traffic weighin-backend \
  --region=europe-west1 \
  --to-latest=false \
  --to-revisions=weighin-backend-[PREVIOUS_REVISION]=100
```

## Health Checks

### Endpoints
- **Health:** `GET /health`
- **Status:** `GET /api/v1/status`

### Expected Responses
```json
// GET /health
{
  "status": "healthy",
  "timestamp": "2026-03-14T10:00:00Z"
}

// GET /api/v1/status
{
  "status": "operational",
  "version": "1.0.0",
  "environment": "production"
}
```

## Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Code reviewed and approved
- [ ] Security scan completed
- [ ] Secrets configured in Secret Manager
- [ ] Environment variables set
- [ ] Firestore indexes deployed
- [ ] Firestore security rules deployed

### Deployment
- [ ] Deploy to staging
- [ ] Run staging tests
- [ ] Verify staging environment
- [ ] Get approval for production
- [ ] Deploy to production
- [ ] Run smoke tests
- [ ] Monitor for errors

### Post-Deployment
- [ ] Verify health endpoints
- [ ] Check logs for errors
- [ ] Monitor metrics
- [ ] Test critical user flows
- [ ] Update documentation
- [ ] Notify stakeholders

## Developer Dashboard Deployment

### Overview
The developer dashboard is a separate Cloud Run service protected by IAM authentication. It provides admin functionality for sprint management (list, archive, delete).

### Prerequisites
- GCP project configured
- Cloud Run API enabled
- Firestore database created
- `gcloud` CLI authenticated

### Deployment Steps

**1. Deploy to Staging:**
```bash
cd src/dev-dashboard
./deploy.sh
```

The script will:
- Get project ID from `gcloud config`
- Build container from source
- Deploy to Cloud Run with `--no-allow-unauthenticated`
- Configure minimal resources (256Mi RAM, 1 CPU, max 1 instance)

**2. Grant IAM Access:**
```bash
# Grant yourself access
gcloud run services add-iam-policy-binding weighin-dev-dashboard \
  --region=europe-west1 \
  --member='user:your-email@example.com' \
  --role='roles/run.invoker'

# Grant access to other admins
gcloud run services add-iam-policy-binding weighin-dev-dashboard \
  --region=europe-west1 \
  --member='user:colleague@example.com' \
  --role='roles/run.invoker'
```

**3. Access the Dashboard:**

**Option A: Local Proxy (Recommended)**
```bash
gcloud run services proxy weighin-dev-dashboard --port=8080 --region=europe-west1
# Then open: http://localhost:8080
```

**Option B: Direct Authenticated Request**
```bash
URL=$(gcloud run services describe weighin-dev-dashboard --region=europe-west1 --format='value(status.url)')
TOKEN=$(gcloud auth print-identity-token)
curl -H "Authorization: Bearer $TOKEN" $URL
```

### Configuration

**Environment Variables:**
- `GCP_PROJECT_ID` - Set automatically by deploy script

**Resource Limits:**
- Memory: 256Mi
- CPU: 1
- Min instances: 0 (scales to zero when not in use)
- Max instances: 1 (single admin user at a time)
- Timeout: 60s

### Security Notes

**IAM Protection:**
- Service is NOT publicly accessible
- Requires GCP authentication
- Only users with `roles/run.invoker` can access
- No OAuth setup needed
- No session management needed

**Audit Trail:**
- All delete operations logged to Cloud Logging (WARNING level)
- All access attempts logged by Cloud Run
- IAM authentication events logged by GCP

**Isolation:**
- Completely separate from main backend service
- No code paths in main backend that could leak admin functionality
- Independent deployment and scaling

### Monitoring

**View Logs:**
```bash
# View all logs
gcloud run services logs read weighin-dev-dashboard --region=europe-west1

# View delete operation logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=weighin-dev-dashboard AND severity=WARNING" --limit=50
```

**Check Service Status:**
```bash
gcloud run services describe weighin-dev-dashboard --region=europe-west1
```

### Rollback

If issues arise, delete the service and redeploy:
```bash
gcloud run services delete weighin-dev-dashboard --region=europe-west1
cd src/dev-dashboard
./deploy.sh
```

### Local Testing

**With Firestore Emulator:**
```bash
# Terminal 1: Start emulator
gcloud emulators firestore start --host-port=localhost:8080

# Terminal 2: Run dashboard
cd src/dev-dashboard
./test_local.sh
```

Access at: http://localhost:8000
