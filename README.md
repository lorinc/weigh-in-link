# Weigh-In Sprint

A time-boxed feedback collection tool for gathering prioritized input from closed groups.

## Project Status

📋 **Planning Phase** - Roadmap and development framework established

## Quick Links

- **[Quick Start Guide](docs/QUICK_START.md)** - Get started quickly
- **[Development Roadmap](docs/ROADMAP.md)** - 6-sprint development plan with UAT
- **[Testing Strategy](docs/TESTING_STRATEGY.md)** - Comprehensive testing approach
- **[Development Discipline](docs/DEVELOPMENT_DISCIPLINE.md)** - Code quality workflow
- **[Functional Spec](docs/weighin_sprint_functional_spec.md)** - Product requirements
- **[Architecture](docs/architecture_gcp.md)** - GCP infrastructure design

## Key Principles

### 1. Testing Code Separate from System Code
```
src/          # System code ONLY
tests/        # Testing code ONLY (completely separate)
```

### 2. UAT with Visible Results
Each sprint ends with UAT showing:
- ✅ Actual test execution (not just "Done")
- ✅ Detailed logs with timestamps
- ✅ Screenshots and videos
- ✅ Coverage reports
- ✅ Performance metrics

### 3. No Patchwork Code
**Two-phase approach:**
- **Explore** on `explore/*` branches (never commit)
- **Implement** cleanly on `fix/*` or `feature/*` branches

## Getting Started

### 1. Install Dependencies
```bash
npm install
```

### 2. Install Git Hooks
```bash
npm run hooks:install
```

This installs hooks that:
- Block debug code (console.log, debugger)
- Validate commit messages
- Run tests before push
- Enforce code quality

### 3. Set Up Development Environment
```bash
# Create test database
createdb weighin_test

# Configure environment
cp tests/uat/sprint-1/.env.test.example tests/uat/sprint-1/.env.test
# Edit .env.test with your settings
```

### 4. Learn the Windsurf Workflows
```bash
# Read Windsurf-specific guide
cat docs/WINDSURF_HOWTO.md

# Quick reference
cat docs/QUICK_REFERENCE.md
```

Available workflows (use with `/` in Cascade chat):
- `/start-exploration` - Begin debugging
- `/implement-clean-fix` - Clean rewrite after exploration
- `/new-feature` - TDD feature development
- `/run-uat` - Execute sprint UAT
- `/quality-check` - Pre-commit/push checks

### 5. Start Development
```bash
# Read the roadmap
cat docs/ROADMAP.md

# Read development discipline
cat docs/DEVELOPMENT_DISCIPLINE.md

# Begin Sprint 1
# See docs/ROADMAP.md for deliverables
```

## Development Workflow

### For Bug Fixes

```bash
# 1. EXPLORE (find root cause)
git checkout -b explore/bug-description
# Debug freely, add logs, try approaches
# DO NOT COMMIT

# 2. IMPLEMENT (clean rewrite)
git checkout main
git branch -D explore/bug-description
git checkout -b fix/bug-description

# Write test that reproduces bug
# Implement minimal fix
# Remove all debug code

git add <only files needed>
git commit -m "fix: description

Root cause: ...
Solution: ...

Fixes: #123"

git push origin fix/bug-description
# Open PR
```

### For New Features

```bash
git checkout -b feature/feature-name

# Implement with tests
# Follow TDD approach

git add <files>
git commit -m "feat: description"
git push origin feature/feature-name
# Open PR
```

## Quality Checks

### Before Commit
```bash
npm run pre-commit
```
- Runs linter
- Runs unit tests
- Blocks if debug code found

### Before Push
```bash
npm run pre-push
```
- Runs all tests
- Checks coverage (≥80%)
- Runs build
- Security audit

### Manual Checks
```bash
# Lint
npm run lint

# Format
npm run format

# Tests
npm run test

# Coverage
npm run test:coverage
```

## Git Hooks

Hooks are installed in `.git/hooks/` and enforce:

- **pre-commit:** No debug code, linting passes, tests pass
- **commit-msg:** Proper format (e.g., `fix: description`)
- **pre-push:** Full test suite, coverage ≥80%, build succeeds

**Bypass (use sparingly):**
```bash
git commit --no-verify
git push --no-verify
```

## Branch Naming

- `explore/*` - Exploration only (never merged)
- `fix/*` - Bug fixes
- `feat/*` - New features
- `refactor/*` - Code improvements
- `test/*` - Test additions
- `docs/*` - Documentation

## Commit Message Format

```
<type>: <short summary> (max 72 chars)

<detailed explanation>

Root cause: <for bug fixes>
Solution: <approach taken>

Fixes: #<issue-number>
```

**Types:** `fix`, `feat`, `refactor`, `test`, `docs`, `perf`, `chore`

## Sprint Structure

| Sprint | Duration | Focus | UAT Tests |
|--------|----------|-------|-----------|
| 1 | 2 weeks | Foundation & Database | 28 tests |
| 2 | 2 weeks | Sprint Creation & Admin | 26 tests |
| 3 | 2 weeks | Participant Flow & Topics | 50 tests |
| 4 | 2 weeks | Support System & Notes | 55 tests |
| 5 | 2 weeks | Moderation & LLM | 63 tests |
| 6 | 2 weeks | Production Hardening | 46 tests |

## Running Tests

```bash
# Unit tests
npm run test:unit

# Integration tests
npm run test:integration

# E2E tests
npm run test:e2e

# All tests
npm test

# With coverage
npm run test:coverage

# Watch mode
npm run test:watch

# UAT for specific sprint
cd tests/uat/sprint-1
./run-all.sh
```

## Project Structure

```
weighin.link/
├── src/                           # SYSTEM CODE
│   ├── frontend/                  # Next.js frontend
│   ├── backend/                   # Express/FastAPI backend
│   └── shared/                    # Shared types/utils
│
├── tests/                         # TESTING CODE (separate)
│   ├── unit/                      # Unit tests
│   ├── integration/               # Integration tests
│   ├── e2e/                       # End-to-end tests
│   ├── uat/                       # User acceptance tests
│   │   ├── sprint-1/
│   │   ├── sprint-2/
│   │   └── ...
│   ├── fixtures/                  # Test data
│   ├── helpers/                   # Test utilities
│   └── mocks/                     # Mock services
│
├── docs/                          # Documentation
│   ├── ROADMAP.md
│   ├── TESTING_STRATEGY.md
│   ├── DEVELOPMENT_DISCIPLINE.md
│   ├── QUICK_START.md
│   ├── weighin_sprint_functional_spec.md
│   └── architecture_gcp.md
│
├── .git-hooks/                    # Git hooks
│   ├── pre-commit
│   ├── commit-msg
│   ├── pre-push
│   └── install.sh
│
├── .github/
│   ├── workflows/
│   │   └── quality-checks.yml     # CI/CD
│   └── pull_request_template.md
│
├── infrastructure/                # IaC (Terraform)
├── .gitmessage                    # Commit template
├── .eslintrc.js                   # Linting config
├── .prettierrc.js                 # Formatting config
└── package.json
```

## Anti-Patterns to Avoid

❌ **Don't commit exploratory code**
```bash
# BAD
git checkout -b explore/debug
# ... debug, try things ...
git add .
git commit -m "trying to fix"
```

❌ **Don't commit debug code**
```javascript
// BAD
console.log('DEBUG:', data);
debugger;
```

❌ **Don't commit commented code**
```javascript
// BAD
// const oldWay = () => { ... };
// const secondTry = () => { ... };
const finalVersion = () => { ... };
```

✅ **Do clean implementations**
```bash
# GOOD
git checkout -b explore/debug
# ... find root cause ...
git checkout main
git branch -D explore/debug
git checkout -b fix/issue
# ... clean implementation ...
git commit -m "fix: clear description"
```

## CI/CD

GitHub Actions runs on every PR:
- ✅ Linting
- ✅ Unit tests
- ✅ Integration tests
- ✅ E2E tests
- ✅ Coverage check (≥80%)
- ✅ Build verification
- ✅ Security audit
- ✅ Branch name validation
- ✅ Commit message validation

## Code Review

All PRs require:
- ✅ 1+ approval
- ✅ All CI checks passing
- ✅ No debug code
- ✅ No commented code
- ✅ Tests included
- ✅ Documentation updated
- ✅ Clean commit history

Use the PR template in `.github/pull_request_template.md`

## Success Metrics

Each sprint UAT must achieve:
- **Test pass rate:** ≥ 95%
- **Code coverage:** ≥ 80%
- **Performance:** All endpoints < 1s
- **Security:** No critical vulnerabilities
- **Documentation:** All features documented

## Resources

### Documentation
- [Quick Start](docs/QUICK_START.md)
- [Roadmap](docs/ROADMAP.md)
- [Testing Strategy](docs/TESTING_STRATEGY.md)
- [Development Discipline](docs/DEVELOPMENT_DISCIPLINE.md)
- [Functional Spec](docs/weighin_sprint_functional_spec.md)
- [Architecture](docs/architecture_gcp.md)

### Tools
- [Jest](https://jestjs.io/) - Unit/integration testing
- [Playwright](https://playwright.dev/) - E2E testing
- [ESLint](https://eslint.org/) - Linting
- [Prettier](https://prettier.io/) - Formatting

## Contributing

1. Read [Development Discipline](docs/DEVELOPMENT_DISCIPLINE.md)
2. Install git hooks: `npm run hooks:install`
3. Create feature/fix branch (not explore)
4. Write tests first (TDD)
5. Implement cleanly
6. Run quality checks: `npm run pre-push`
7. Open PR with clear description
8. Address review feedback
9. Merge after approval

## License

Private project - All rights reserved

## Contact

For questions about the development process:
- Review documentation in `docs/`
- Check UAT README files in `tests/uat/sprint-{N}/`
- Consult the roadmap for sprint context
