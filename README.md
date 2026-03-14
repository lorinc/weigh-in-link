# Weigh-In Sprint

A time-boxed feedback collection tool for gathering prioritized input from closed groups. Optimized for fast setup, easy participation, clear prioritization, and consolidated feedback.

## Quick Start

### Developer Dashboard (Admin Access)
Access the admin dashboard for sprint management:
```bash
cd src/dev-dashboard
./open-dashboard.sh
```
Opens secure IAM-authenticated dashboard at `http://localhost:8080`

**Requirements:** 
- `gcloud` CLI authenticated
- `roles/run.invoker` IAM permission on `weighin-dev-dashboard` service

See [DEPLOYMENT.md](docs/DEPLOYMENT.md#developer-dashboard-deployment) for details.

## Documentation

- **[FUNCTIONAL_SPEC.md](docs/FUNCTIONAL_SPEC.md)** - What the product does
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - How it's built (infrastructure, services)
- **[DATA_MODEL.md](docs/DATA_MODEL.md)** - Database schema
- **[COMPONENTS.md](docs/COMPONENTS.md)** - Code inventory (services, routes, models)
- **[TEST_DESIGN.md](docs/TEST_DESIGN.md)** - Test strategy and philosophy
- **[TEST_EXECUTION.md](docs/TEST_EXECUTION.md)** - How to run tests (commands, setup, troubleshooting)
- **[PROJECT_PLAN.md](docs/PROJECT_PLAN.md)** - Sprint breakdown, status, next priorities
- **[DELIVERY.md](docs/DELIVERY.md)** - Features shipped, tests passing, deployments
- **[DEPLOYMENT.md](docs/DEPLOYMENT.md)** - Infrastructure setup, deploy commands, monitoring
