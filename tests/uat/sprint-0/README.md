# Sprint 0 UAT - Infrastructure & CI/CD

This directory contains User Acceptance Tests for Sprint 0: GCP Infrastructure & CI/CD Setup.

## Test Coverage

### Infrastructure Validation (`infrastructure.test.js`)
- Cloud Run services exist and are accessible
- Cloud SQL instance is running with correct configuration
- VPC network and subnets are created
- Cloud Armor security policy is configured
- Service accounts have correct permissions
- Secret Manager secrets are created

### CI/CD Pipeline (`cicd-pipeline.test.js`)
- Build triggers are configured
- Pipeline executes all stages successfully
- Security scans run and pass
- Container images are built and pushed
- Deployments to staging succeed

### Security Scanning (`security-scanning.test.js`)
- npm audit passes with no high/critical vulnerabilities
- Snyk scan passes
- Container vulnerability scanning passes
- Dependabot is configured
- Security policies are enforced

### Monitoring (`monitoring.test.js`)
- Monitoring dashboards exist
- Uptime checks are configured
- Alert policies are active
- Notification channels are set up
- Logs are being collected

## Prerequisites

Before running these tests, ensure:
1. GCP project is created
2. Terraform has been applied successfully
3. Cloud Build pipelines have run at least once
4. You have appropriate GCP credentials configured

## Running Tests

```bash
# Install dependencies
npm install

# Run all tests
npm test

# Run specific test suite
npm test infrastructure.test.js

# Run with verbose output
npm test -- --verbose

# Generate coverage report
npm test -- --coverage
```

## Environment Variables

Set these environment variables before running tests:

```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"
export ENVIRONMENT="staging"  # or "production"
```

## Expected Output

All tests should pass with 100% success rate:

```
✓ Infrastructure Validation (12 tests)
✓ CI/CD Pipeline (8 tests)
✓ Security Scanning (10 tests)
✓ Monitoring (6 tests)

Test Suites: 4 passed, 4 total
Tests:       36 passed, 36 total
Time:        12.445s
```

## Artifacts

Test artifacts are saved to `artifacts/`:
- `terraform-plan.txt` - Terraform execution plan
- `infrastructure-diagram.png` - Architecture diagram
- `cicd-pipeline-log.txt` - Pipeline execution log
- `security-scan-report.json` - Vulnerability scan results
