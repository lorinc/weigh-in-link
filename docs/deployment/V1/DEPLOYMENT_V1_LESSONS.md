# Lessons Learned - Deployment Session (2026-03-12)

## Critical Failures & Root Causes

### 1. **NEVER ASSUME PROJECT CONFIGURATION**
**What happened:** Assumed project ID was "weighin-link" based on repository name, when actual project was "weigh-in-link" (with hyphens).
**Impact:** Multiple failed Cloud Build attempts, wasted ~15 minutes
**Lesson:** ALWAYS verify project ID explicitly before any GCP operations:
```bash
gcloud config get-value project
gcloud projects describe <project-id> --format='value(projectNumber,projectId)'
```

### 2. **Infrastructure Prerequisites Must Be Validated First**
**What happened:** Attempted to run Cloud Build deployments before:
- Terraform state bucket existed
- Required APIs were enabled (Cloud Resource Manager, Firestore)
- Cloud Build service account had proper IAM permissions
- Firestore database was created

**Failed attempts:**
- Build #9fd944c6: Missing Terraform state bucket
- Build #c488c54c: Missing Cloud Resource Manager API
- Build #538a1b69: Missing IAM permissions
- Build #22cc14b6: Still missing IAM permissions (propagation delay)

**Lesson:** Create a pre-flight checklist and validate BEFORE triggering builds:
```bash
# 1. Check APIs enabled
gcloud services list --enabled --project=<project>

# 2. Check IAM permissions
gcloud projects get-iam-policy <project>

# 3. Check Terraform state bucket exists
gsutil ls gs://<project>-terraform-state-*

# 4. Check Firestore database exists
gcloud firestore databases list --project=<project>
```

### 3. **Cloud Build Variable Escaping**
**What happened:** Cloud Build config used `$BACKEND_URL` which was interpreted as a substitution variable instead of a shell variable.
**Error:** `invalid value for 'build.substitutions': key in the template "BACKEND_URL" is not a valid built-in substitution`
**Fix:** Use `$$BACKEND_URL` to escape shell variables in Cloud Build YAML
**Lesson:** In Cloud Build configs, shell variables need `$$` prefix, substitution variables use single `$`

### 4. **Terraform-First Approach Failed - Pivoted to Manual Deployment**
**What happened:** Spent ~20 minutes trying to fix Terraform deployment via Cloud Build, hitting IAM permission issues repeatedly.
**Decision:** Abandoned Terraform automation, manually deployed backend using simpler approach:
```bash
# Build image
gcloud builds submit --tag gcr.io/<project>/weighin-backend:latest

# Deploy to Cloud Run
gcloud run deploy weighin-backend-staging --image=... --region=...
```
**Lesson:** For POC/initial deployment, manual deployment is faster than debugging complex CI/CD pipelines. Automate AFTER manual process works.

### 5. **Test Environment Configuration Mismatch**
**What happened:** UAT tests were configured for PostgreSQL but infrastructure migrated to Firestore.
**Impact:** Had to rewrite entire test suite during deployment session
**Lesson:** Keep test configurations in sync with infrastructure decisions. When migrating databases, update tests FIRST, then deploy.

### 6. **Firebase Admin SDK Default Credentials Issue**
**What happened:** Firebase Admin SDK used default gcloud credentials pointing to wrong project ("docx2chat-poc" instead of "weigh-in-link").
**Error:** `Cloud Firestore API has not been used in project docx2chat-poc`
**Fix:** Explicitly set project ID in Firebase Admin initialization:
```javascript
admin.initializeApp({
  credential: admin.credential.applicationDefault(),
  projectId: process.env.GCP_PROJECT_ID  // MUST be explicit
});
```
**Lesson:** Never rely on default credentials for multi-project environments. Always specify project ID explicitly.

### 7. **Missing Firestore Database**
**What happened:** Deployed backend and ran tests before creating Firestore database.
**Error:** `5 NOT_FOUND` when trying to write to Firestore
**Lesson:** Database creation is a prerequisite, not an automatic step. Add to deployment checklist.

## Workarounds That Became Permanent Solutions

### 1. **Skipped Terraform Automation**
**Original plan:** Use Cloud Build to run Terraform and deploy everything automatically
**Workaround:** Manual deployment using gcloud commands
**Status:** Works, but not automated
**TODO:** Fix Terraform IAM permissions and re-enable automation later

### 2. **Simplified Cloud Build Config**
**Original plan:** Use complex cloudbuild-staging.yaml with Terraform integration
**Workaround:** Created simple cloudbuild config that just builds Docker image
**Status:** Functional but incomplete
**TODO:** Re-integrate Terraform once permissions are sorted

## Things That Worked Well

1. **Backend Docker build** - Clean, fast, no issues
2. **Cloud Run deployment** - Simple, worked first try after image was built
3. **Firestore database creation** - Single command, instant success
4. **UAT test conversion** - Once Firestore was ready, all 15 tests passed immediately

## Process Improvements Needed

### Pre-Deployment Checklist
```bash
# 1. Verify project configuration
gcloud config get-value project
echo $GCP_PROJECT_ID

# 2. Enable required APIs
gcloud services enable \
  run.googleapis.com \
  firestore.googleapis.com \
  cloudbuild.googleapis.com \
  cloudresourcemanager.googleapis.com \
  containerregistry.googleapis.com

# 3. Create Terraform state bucket
gsutil mb -p $PROJECT_ID -l europe-west1 gs://$PROJECT_ID-terraform-state-staging
gsutil versioning set on gs://$PROJECT_ID-terraform-state-staging

# 4. Grant Cloud Build permissions
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
CB_SA="$PROJECT_NUMBER@cloudbuild.gserviceaccount.com"
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CB_SA" \
  --role="roles/editor"
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CB_SA" \
  --role="roles/iam.securityAdmin"

# 5. Create Firestore database
gcloud firestore databases create \
  --location=europe-west1 \
  --type=firestore-native \
  --project=$PROJECT_ID

# 6. Create terraform.tfvars
cat > infrastructure/terraform/environments/staging/terraform.tfvars << EOF
project_id  = "$PROJECT_ID"
alert_email = "your-email@example.com"
EOF
```

### Testing Strategy
1. **Update tests BEFORE infrastructure changes** - Don't migrate database and then fix tests
2. **Test locally with emulator first** - Use Firestore emulator for faster iteration
3. **Validate credentials** - Check which project credentials point to before running tests

## Time Wasted Breakdown

- **Wrong project ID assumption:** ~5 minutes
- **Missing Terraform state bucket:** ~3 minutes
- **Missing API enablement:** ~5 minutes
- **IAM permission issues:** ~15 minutes (multiple retry cycles)
- **Cloud Build variable escaping:** ~2 minutes
- **Trying to fix Terraform automation:** ~20 minutes (abandoned)
- **Firebase credentials pointing to wrong project:** ~3 minutes
- **Missing Firestore database:** ~2 minutes

**Total wasted time:** ~55 minutes
**Actual deployment time (once prerequisites met):** ~5 minutes

## Key Takeaway

**"Infrastructure as Code" doesn't mean "Infrastructure Magically Works"**

The deployment would have taken 5 minutes if:
1. Project ID was verified upfront
2. Prerequisites checklist was completed first
3. Manual deployment was attempted before automation

Instead, spent an hour debugging automation that wasn't needed for initial deployment.

## Recommended Workflow for Future Deployments

1. **Verify** - Check project ID, credentials, quotas
2. **Prepare** - Enable APIs, create buckets, set IAM
3. **Manual** - Deploy manually first, validate it works
4. **Automate** - Once manual works, codify it
5. **Test** - Run UAT against deployed infrastructure
6. **Document** - Update deployment guides with actual commands used

## Files to Update Based on This Session

- [ ] `infrastructure/DEPLOYMENT_GUIDE.md` - Add pre-flight checklist
- [ ] `infrastructure/QUICK_DEPLOY.md` - Update with actual working commands
- [ ] `.github/workflows/` - Add deployment workflow (once Terraform fixed)
- [ ] `tests/uat/sprint-1/README.md` - Update for Firestore instead of PostgreSQL
- [ ] `docs/TROUBLESHOOTING.md` - Add common deployment errors and fixes
