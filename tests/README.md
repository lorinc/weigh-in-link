# Tests Directory

This directory contains **all testing code** for the Weigh-In Sprint project.

**Key Principle:** Testing code is completely separate from system code (`src/`).

## Structure

```
tests/
├── unit/              # Unit tests for individual functions/components
├── integration/       # Integration tests for API endpoints and services
├── e2e/              # End-to-end tests for complete user flows
├── uat/              # User Acceptance Tests for sprint deliverables
├── load/             # Load and performance tests
├── security/         # Security and vulnerability tests
├── fixtures/         # Test data (JSON files)
├── helpers/          # Test utilities and setup functions
└── mocks/            # Mock implementations of external services
```

## Quick Start

### Run All Unit Tests
```bash
npm run test:unit
```

### Run All Integration Tests
```bash
npm run test:integration
```

### Run All E2E Tests
```bash
npm run test:e2e
```

### Run UAT for Specific Sprint
```bash
cd tests/uat/sprint-1
./run-all.sh
```

## Documentation

- **Testing Strategy:** See `docs/TESTING_STRATEGY.md`
- **Roadmap:** See `docs/ROADMAP.md`
- **UAT Details:** See `tests/uat/sprint-{N}/README.md`

## Test Types

### Unit Tests (`unit/`)
- Test individual functions and components in isolation
- Fast execution (< 100ms per test)
- High coverage target (≥ 80%)
- Framework: Jest (backend), Vitest (frontend)

### Integration Tests (`integration/`)
- Test interactions between components
- Database and API integration
- Medium execution time (< 1s per test)
- Framework: Jest + Supertest

### E2E Tests (`e2e/`)
- Test complete user flows through UI
- Browser automation
- Slower execution (< 30s per test)
- Framework: Playwright

### UAT Tests (`uat/`)
- Validate sprint deliverables
- End-of-sprint acceptance testing
- Mixed frameworks
- Generates artifacts (videos, screenshots, reports)

### Load Tests (`load/`)
- Performance and scalability testing
- Concurrent user simulation
- Framework: Artillery or k6

### Security Tests (`security/`)
- Vulnerability scanning
- Penetration testing
- Framework: OWASP ZAP, npm audit

## Test Data

### Fixtures (`fixtures/`)
Predefined test data in JSON format:
- `sprints.json` - Sample sprint data
- `participants.json` - Sample participant data
- `topics.json` - Sample topic data

### Helpers (`helpers/`)
Reusable test utilities:
- `database.js` - Database setup/teardown
- `api-client.js` - API request helpers
- `auth.js` - Authentication helpers
- `assertions.js` - Custom assertions

### Mocks (`mocks/`)
Mock implementations of external services:
- `vertex-ai.js` - Mock LLM service
- `email-service.js` - Mock email sending
- `cloud-storage.js` - Mock file storage

## Running Tests

### Local Development
```bash
# Install dependencies
npm install

# Run specific test file
npm test tests/unit/backend/services/pseudonym-generator.test.js

# Run tests in watch mode
npm run test:unit -- --watch

# Run with coverage
npm run test:unit -- --coverage
```

### CI/CD
Tests run automatically on:
- Every push to main branch
- Every pull request
- Nightly builds

See `.github/workflows/test.yml` for CI configuration.

## Coverage Requirements

| Test Type | Minimum | Target |
|-----------|---------|--------|
| Unit | 70% | 80% |
| Integration | 60% | 70% |
| E2E | Critical paths | All flows |

## Best Practices

1. **Test Independence** - Each test runs independently
2. **Deterministic** - Tests produce same results every time
3. **Fast** - Unit tests < 100ms, integration < 1s
4. **Meaningful** - Clear assertions and error messages
5. **Organized** - Group related tests with describe blocks

## Troubleshooting

### Tests Failing
1. Check test logs for error details
2. Verify environment variables in `.env.test`
3. Ensure database is running and clean
4. Check for test isolation issues

### Slow Tests
1. Run tests in parallel
2. Use `test.only` during development
3. Optimize database seeding
4. Mock external services

### Coverage Issues
1. Review coverage report (HTML)
2. Add tests for uncovered code
3. Remove dead code if applicable

## Contributing

When adding new features:
1. Write unit tests first (TDD)
2. Add integration tests for API endpoints
3. Add E2E tests for user flows
4. Update UAT tests for sprint deliverables
5. Ensure coverage meets minimum requirements

## UAT Process

Each sprint ends with a UAT session:

1. **Pre-Session**
   - All tests passing in CI/CD
   - Test artifacts generated
   - UAT environment deployed

2. **During Session**
   - Live test execution demonstration
   - Review logs and output
   - Inspect artifacts
   - Verify acceptance criteria

3. **Post-Session**
   - Document issues
   - Sign-off or schedule fixes
   - Archive artifacts

See individual sprint UAT README files for details.

## Resources

- [Jest Documentation](https://jestjs.io/)
- [Playwright Documentation](https://playwright.dev/)
- [Testing Best Practices](https://testingjavascript.com/)
- [Project Testing Strategy](../docs/TESTING_STRATEGY.md)
