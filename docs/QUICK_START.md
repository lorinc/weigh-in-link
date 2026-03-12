# Quick Start Guide — Weigh-In Sprint Development

## Overview

This project follows a **sprint-based roadmap** with **UAT (User Acceptance Testing)** at the end of each sprint. Testing code is kept completely separate from system code.

## Key Documents

1. **`docs/ROADMAP.md`** - Complete 6-sprint development plan with UAT details
2. **`docs/TESTING_STRATEGY.md`** - Testing approach and organization
3. **`docs/weighin_sprint_functional_spec.md`** - Product requirements
4. **`docs/architecture_gcp.md`** - GCP infrastructure design

## Project Structure

```
weighin.link/
├── src/                    # SYSTEM CODE (application)
│   ├── frontend/
│   ├── backend/
│   └── shared/
├── tests/                  # TESTING CODE (completely separate)
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── uat/
│       ├── sprint-1/      # Foundation & Database
│       ├── sprint-2/      # Sprint Creation & Admin
│       ├── sprint-3/      # Participant Flow & Topics
│       ├── sprint-4/      # Support System & Notes
│       ├── sprint-5/      # Moderation & LLM
│       └── sprint-6/      # Production Hardening
├── docs/
└── infrastructure/
```

## Sprint Overview

| Sprint | Duration | Focus | UAT Deliverable |
|--------|----------|-------|-----------------|
| 1 | 2 weeks | Foundation & Database | Database schema + API tests |
| 2 | 2 weeks | Sprint Creation & Admin | E2E sprint creation flow |
| 3 | 2 weeks | Participant Flow & Topics | Complete participant journey |
| 4 | 2 weeks | Support System & Notes | Support allocation & notes |
| 5 | 2 weeks | Moderation & LLM | Reporting & duplicate detection |
| 6 | 2 weeks | Production Hardening | Load testing & security |

## UAT Process

Each sprint ends with a **live UAT session** where you:

1. **Watch tests execute** (not just see "Done")
2. **Review test logs** (detailed execution output)
3. **Inspect artifacts** (videos, screenshots, reports)
4. **Verify acceptance criteria** (checklist validation)
5. **Sign off or request fixes**

### Example UAT Execution

```bash
# Navigate to sprint UAT folder
cd tests/uat/sprint-1

# Run all tests with artifacts
./run-all.sh
```

**Output includes:**
- ✅ Test execution logs with timestamps
- ✅ Pass/fail results for each test
- ✅ Code coverage reports (HTML)
- ✅ Database schema dumps
- ✅ Screenshots/videos (for E2E tests)
- ✅ Performance metrics

## Getting Started

### 1. Review the Roadmap
```bash
cat docs/ROADMAP.md
```

Understand:
- Sprint goals and deliverables
- UAT criteria for each sprint
- Expected test output
- Success metrics

### 2. Review Testing Strategy
```bash
cat docs/TESTING_STRATEGY.md
```

Understand:
- Test organization
- Test types (unit, integration, E2E, UAT)
- Coverage requirements
- Best practices

### 3. Set Up Development Environment

```bash
# Install dependencies
npm install

# Set up test database
createdb weighin_test

# Configure environment
cp tests/uat/sprint-1/.env.test.example tests/uat/sprint-1/.env.test
# Edit .env.test with your database credentials
```

### 4. Start Sprint 1 Development

**Deliverables:**
- GCP project setup
- Database schema (PostgreSQL)
- API scaffolding
- Authentication middleware
- Health check endpoints

**UAT Criteria:**
- [ ] Database migrations run successfully
- [ ] All tables created with correct schema
- [ ] Foreign key constraints validated
- [ ] API health endpoint returns 200
- [ ] Admin token generation works
- [ ] Session token validation works

### 5. Run Sprint 1 UAT

```bash
cd tests/uat/sprint-1
./run-all.sh
```

**Expected output:**
```
Sprint 1 UAT - Foundation & Database
====================================

✓ Database schema validation (15 tests)
✓ API health checks (5 tests)
✓ Authentication (8 tests)

Test Suites: 3 passed, 3 total
Tests:       28 passed, 28 total
Coverage:    87.5%

Artifacts saved to: artifacts/2026-03-12-140000/
```

## Development Workflow

### For Each Sprint:

1. **Review sprint goals** in `docs/ROADMAP.md`
2. **Implement features** in `src/`
3. **Write tests** in `tests/` (unit, integration, E2E)
4. **Run tests locally** as you develop
5. **Prepare UAT** in `tests/uat/sprint-{N}/`
6. **Execute UAT** at sprint end
7. **Review artifacts** and verify acceptance criteria
8. **Sign off** or fix issues
9. **Move to next sprint**

### Daily Development:

```bash
# Run unit tests (fast feedback)
npm run test:unit -- --watch

# Run integration tests
npm run test:integration

# Run E2E tests for specific feature
npm run test:e2e -- participant-flow

# Check coverage
npm run test:unit -- --coverage
```

## Testing Principles

### 1. Separation of Concerns
- **System code:** `src/` only
- **Testing code:** `tests/` only
- No test code in production builds

### 2. Test Independence
- Each test runs independently
- No shared state between tests
- Clean database before each test

### 3. Visible Results
- Not just "Done" messages
- Actual test execution logs
- Screenshots and videos
- Performance metrics
- Coverage reports

### 4. Comprehensive Artifacts
Every UAT generates:
- `test-results.json` - Machine-readable results
- `test-log.txt` - Human-readable execution log
- `coverage-report.html` - Code coverage visualization
- `screenshots/` - Visual evidence
- `videos/` - Screen recordings
- `performance-metrics.json` - Timing data

## Example: Sprint 1 UAT Structure

```
tests/uat/sprint-1/
├── README.md                      # Test plan and instructions
├── package.json                   # Dependencies
├── .env.test.example              # Environment template
├── run-all.sh                     # Master test runner
├── database-schema.test.js        # Schema validation tests
├── api-health.test.js             # API health tests
├── auth-tokens.test.js            # Authentication tests
└── artifacts/                     # Generated during test run
    ├── 2026-03-12-140000/
    │   ├── test-results.json
    │   ├── test-log.txt
    │   ├── coverage-report.html
    │   └── database-schema-dump.sql
    └── latest/                    # Symlink to most recent
```

## UAT Session Checklist

### Pre-Session
- [ ] All tests passing in CI/CD
- [ ] Test artifacts generated
- [ ] UAT environment deployed
- [ ] Test data prepared

### During Session
- [ ] Demonstrate test execution live
- [ ] Show test logs and output
- [ ] Review all artifacts
- [ ] Walk through acceptance criteria
- [ ] Answer questions

### Post-Session
- [ ] Document any issues found
- [ ] Update test cases if needed
- [ ] Sign-off received (or fixes scheduled)
- [ ] Artifacts archived

## Success Metrics

Each sprint UAT must achieve:
- **Test pass rate:** ≥ 95%
- **Code coverage:** ≥ 80% for new code
- **Performance:** All endpoints < 1s response time
- **Security:** No critical or high vulnerabilities
- **Documentation:** All features documented

## Common Commands

```bash
# Run all unit tests
npm run test:unit

# Run all integration tests
npm run test:integration

# Run all E2E tests
npm run test:e2e

# Run specific sprint UAT
cd tests/uat/sprint-{N} && ./run-all.sh

# View coverage report
open coverage/index.html

# Clean test database
npm run db:clean:test

# Run migrations
npm run db:migrate:test
```

## Troubleshooting

### Tests Failing
1. Check test logs in `artifacts/*/test-log.txt`
2. Review error messages
3. Verify environment variables
4. Ensure database is clean

### Coverage Below Target
1. Open `coverage-report.html`
2. Identify uncovered lines
3. Add tests for uncovered code
4. Remove dead code if applicable

### UAT Script Won't Run
```bash
# Make script executable
chmod +x tests/uat/sprint-1/run-all.sh

# Check prerequisites
node --version  # Should be 18+
psql --version  # Should be 15+
```

## Development Discipline

**Critical:** This project follows strict discipline to prevent patchwork code.

### The Two-Phase Approach

**Phase 1: EXPLORE** (No git add)
- Create `explore/*` branch
- Try different approaches freely
- Add debug code and logging
- Find root cause
- **DO NOT COMMIT**

**Phase 2: IMPLEMENT** (Clean rewrite)
- Discard exploratory code
- Create `fix/*` or `feature/*` branch
- Rewrite from clear perspective
- Commit only clean implementation

### Quick Commands

```bash
# Install git hooks (prevents debug code commits)
npm run hooks:install

# Start exploration (no commits allowed)
git checkout -b explore/debug-issue

# After finding root cause, implement cleanly
git checkout main
git branch -D explore/debug-issue
git checkout -b fix/issue-description

# Quality checks before commit
npm run pre-commit

# Quality checks before push
npm run pre-push
```

### Git Hooks Installed

- **pre-commit:** Blocks debug code, runs linter and tests
- **commit-msg:** Validates commit message format
- **pre-push:** Runs full test suite and coverage check

See `docs/DEVELOPMENT_DISCIPLINE.md` for complete workflow.

## Next Steps

1. ✅ Review this guide
2. ✅ Read `docs/ROADMAP.md` for sprint details
3. ✅ Read `docs/TESTING_STRATEGY.md` for testing approach
4. ✅ Read `docs/DEVELOPMENT_DISCIPLINE.md` for code quality workflow
5. ⏭️ Set up development environment
6. ⏭️ Install git hooks: `npm run hooks:install`
7. ⏭️ Begin Sprint 1 development
8. ⏭️ Run Sprint 1 UAT
9. ⏭️ Continue through sprints 2-6

## Questions?

- **Roadmap details:** See `docs/ROADMAP.md`
- **Testing approach:** See `docs/TESTING_STRATEGY.md`
- **Development discipline:** See `docs/DEVELOPMENT_DISCIPLINE.md`
- **Product requirements:** See `docs/weighin_sprint_functional_spec.md`
- **Architecture:** See `docs/architecture_gcp.md`
- **UAT specifics:** See `tests/uat/sprint-{N}/README.md`
