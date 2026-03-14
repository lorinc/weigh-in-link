# How This Project Is Documented

## The 10 Documents

All documentation lives in flat `docs/` folder. No subfolders except `docs/plan/`.

1. **FUNCTIONAL_SPEC.md** - What the product does
2. **ARCHITECTURE.md** - How it's built (infrastructure, services)
3. **DATA_MODEL.md** - Database schema
4. **COMPONENTS.md** - Code inventory (services, routes, models)
5. **TEST_DESIGN.md** - Test strategy and philosophy
6. **TEST_EXECUTION.md** - How to run tests (commands, setup, troubleshooting)
7. **PROJECT_PLAN.md** - Sprint breakdown, status, next priorities
8. **DELIVERY.md** - Dense delivery log (features shipped, tests passing, deployments, infra scripts, git automation updates)
9. **DEPLOYMENT.md** - Infrastructure setup, deploy commands, monitoring
10. **README.md** - 3-sentence summary + links to above 9 docs + quick start

## What Goes Where

### FUNCTIONAL_SPEC.md
- Product purpose, principles, scope
- User roles, flows, validation rules
- MVP vs excluded features
- **NOT:** Implementation, data models, architecture, code

### ARCHITECTURE.md
- System components (Cloud Run, Firestore, etc)
- Technology choices with rationale
- Deployment topology
- **NOT:** Data schemas, API specs, code examples

### DATA_MODEL.md
- Firestore collections, documents, fields, types
- Indexes, security rules structure
- Relationships
- **NOT:** Business logic, API endpoints, implementation

### COMPONENTS.md
- Backend: services, routes, models (what exists, purpose)
- Frontend: pages, components (when built)
- Shared utilities
- **NOT:** Implementation details, just inventory

### TEST_DESIGN.md
- Test strategy (unit/integration/e2e/UAT)
- Coverage requirements
- Test organization and philosophy
- **NOT:** Executable commands, setup steps, troubleshooting

### TEST_EXECUTION.md
- Executable commands for running tests
- Environment setup (prerequisites, env vars)
- Firestore emulator commands
- Troubleshooting common errors
- **NOT:** Test strategy, philosophy, coverage goals

### PROJECT_PLAN.md
- Sprint breakdown with deliverables
- Current sprint status
- Next 3 priorities
- **NOT:** Implementation details, test results

### DELIVERY.md
Dense table format:
```
Sprint | Features | Tests | Status | Notes
1      | Auth, DB | 38/38 | ✅     | Foundation
2      | UI       | 26/26 | ✅     | Sprint creation
3      | Topics   | 15/20 | 🚧     | Fingerprint restore added
```
Per sprint: Features, API endpoints, files created, dependencies, test execution summary (scope, environment, results), breaking changes, migration steps, infrastructure changes, deployment history, performance metrics, security audits, cost tracking
**NOT:** Narratives, explanations, implementation details

### DEPLOYMENT.md
- GCP project setup steps
- Environment configs (dev/staging/prod)
- Deploy commands
- Monitoring setup, alerts
- **NOT:** Architecture theory, why we chose GCP

### README.md
- 3-sentence project summary
- Links to 9 docs above
- Quick start (install, run, test)
- **NOT:** Duplicating anything from other docs

## Rules

1. **No overlap** - Each fact lives in exactly one document
2. **No narratives** - Especially in DELIVERY.md, keep it dense
3. **No feature-specific docs** - Features go in DELIVERY.md
4. **No sprint implementation docs** - Consolidate into DELIVERY.md
5. **Link, don't duplicate** - README links to docs, doesn't repeat them
6. **Flat structure** - All in docs/ except PROJECT_PLAN.md in docs/plan/

## When You Deliver Something

Update exactly 2 docs:
1. **DELIVERY.md** - Add row to table
2. **COMPONENTS.md** - Add new services/routes/models if any

Do NOT create new docs. Do NOT write summaries. Do NOT write narratives.

## Maintenance

- **FUNCTIONAL_SPEC.md** - Update when product requirements change
- **ARCHITECTURE.md** - Update when infrastructure changes
- **DATA_MODEL.md** - Update when schema changes
- **COMPONENTS.md** - Update when code structure changes
- **TEST_DESIGN.md** - Update when test strategy changes
- **TEST_EXECUTION.md** - Update when test commands or setup changes
- **PROJECT_PLAN.md** - Update at sprint boundaries
- **DELIVERY.md** - Update on every delivery
- **DEPLOYMENT.md** - Update when deploy process changes
- **README.md** - Rarely (only if project fundamentals change)
