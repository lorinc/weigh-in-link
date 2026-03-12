# Testing Strategy — Weigh-In Sprint

## Core Principle

**Testing code is completely separate from system code.**

This ensures:
- Clean separation of concerns
- No test pollution in production builds
- Easy test maintenance
- Clear test organization
- Independent test evolution

---

## Directory Structure

```
weighin.link/
├── src/                           # SYSTEM CODE ONLY
│   ├── frontend/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── utils/
│   ├── backend/
│   │   ├── api/
│   │   ├── services/
│   │   ├── models/
│   │   └── middleware/
│   └── shared/
│       ├── types/
│       └── constants/
│
├── tests/                         # TESTING CODE ONLY
│   ├── unit/                      # Unit tests
│   │   ├── frontend/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   └── utils/
│   │   └── backend/
│   │       ├── services/
│   │       ├── models/
│   │       └── middleware/
│   │
│   ├── integration/               # Integration tests
│   │   ├── api/
│   │   ├── database/
│   │   └── services/
│   │
│   ├── e2e/                       # End-to-end tests
│   │   ├── sprint-creation/
│   │   ├── participant-flow/
│   │   ├── support-system/
│   │   └── moderation/
│   │
│   ├── uat/                       # User Acceptance Tests
│   │   ├── sprint-1/
│   │   ├── sprint-2/
│   │   ├── sprint-3/
│   │   ├── sprint-4/
│   │   ├── sprint-5/
│   │   └── sprint-6/
│   │
│   ├── load/                      # Load/performance tests
│   │   ├── scenarios/
│   │   └── reports/
│   │
│   ├── security/                  # Security tests
│   │   ├── vulnerability-scans/
│   │   └── penetration-tests/
│   │
│   ├── fixtures/                  # Test data
│   │   ├── sprints.json
│   │   ├── participants.json
│   │   └── topics.json
│   │
│   ├── helpers/                   # Test utilities
│   │   ├── database.js
│   │   ├── api-client.js
│   │   ├── auth.js
│   │   └── assertions.js
│   │
│   └── mocks/                     # Mock implementations
│       ├── vertex-ai.js
│       ├── email-service.js
│       └── cloud-storage.js
│
├── docs/
└── infrastructure/
```

---

## Test Types

### 1. Unit Tests
**Location:** `tests/unit/`  
**Purpose:** Test individual functions, components, and modules in isolation  
**Framework:** Jest (backend), Vitest (frontend)  
**Coverage Target:** ≥ 80%

**Example:**
```javascript
// tests/unit/backend/services/pseudonym-generator.test.js
import { generatePseudonym } from '@/backend/services/pseudonym-generator';

describe('Pseudonym Generator', () => {
  it('generates adjective + animal format', () => {
    const pseudonym = generatePseudonym();
    expect(pseudonym).toMatch(/^[A-Z][a-z]+ [A-Z][a-z]+$/);
  });

  it('generates unique pseudonyms', () => {
    const pseudonyms = new Set();
    for (let i = 0; i < 100; i++) {
      pseudonyms.add(generatePseudonym());
    }
    expect(pseudonyms.size).toBeGreaterThan(90);
  });
});
```

### 2. Integration Tests
**Location:** `tests/integration/`  
**Purpose:** Test interactions between components, API endpoints, database  
**Framework:** Jest + Supertest  
**Coverage Target:** ≥ 70%

**Example:**
```javascript
// tests/integration/api/sprint-creation.test.js
import request from 'supertest';
import { app } from '@/backend/app';
import { db } from '@/tests/helpers/database';

describe('POST /api/v1/sprints', () => {
  beforeEach(async () => {
    await db.clean();
  });

  it('creates sprint and returns URLs', async () => {
    const response = await request(app)
      .post('/api/v1/sprints')
      .send({
        title: 'Test Sprint',
        welcome_message: 'Welcome!',
        starts_at: '2026-04-01T10:00:00Z',
        ends_at: '2026-04-15T10:00:00Z',
        support_budget: 5
      });

    expect(response.status).toBe(201);
    expect(response.body).toHaveProperty('sprint_id');
    expect(response.body).toHaveProperty('admin_url');
    expect(response.body).toHaveProperty('public_url');
    
    // Verify database
    const sprint = await db.sprints.findById(response.body.sprint_id);
    expect(sprint.title).toBe('Test Sprint');
  });
});
```

### 3. End-to-End Tests
**Location:** `tests/e2e/`  
**Purpose:** Test complete user flows through the UI  
**Framework:** Playwright  
**Coverage Target:** All critical user journeys

**Example:**
```javascript
// tests/e2e/sprint-creation/create-and-share.spec.js
import { test, expect } from '@playwright/test';

test('creator can create sprint and access admin URL', async ({ page }) => {
  // Navigate to home
  await page.goto('/');
  
  // Click create sprint
  await page.click('text=Create Weigh-In Sprint');
  
  // Fill form
  await page.fill('[name="title"]', 'Team Feedback Sprint');
  await page.fill('[name="welcome_message"]', 'Share your ideas!');
  await page.fill('[name="starts_at"]', '2026-04-01T10:00');
  await page.fill('[name="ends_at"]', '2026-04-15T10:00');
  
  // Submit
  await page.click('button:has-text("Create Sprint")');
  
  // Verify URLs displayed
  await expect(page.locator('.admin-url')).toBeVisible();
  await expect(page.locator('.public-url')).toBeVisible();
  
  // Copy admin URL
  const adminUrl = await page.locator('.admin-url').textContent();
  
  // Navigate to admin URL
  await page.goto(adminUrl);
  
  // Verify admin dashboard
  await expect(page.locator('h1')).toContainText('Team Feedback Sprint');
  await expect(page.locator('.admin-badge')).toBeVisible();
});
```

### 4. User Acceptance Tests (UAT)
**Location:** `tests/uat/sprint-{N}/`  
**Purpose:** Validate sprint deliverables meet acceptance criteria  
**Framework:** Mixed (Jest, Playwright, custom scripts)  
**Execution:** End of each sprint

**Structure:**
```
tests/uat/sprint-1/
├── package.json
├── README.md                      # Test plan and instructions
├── database-schema.test.js
├── api-health.test.js
├── auth-tokens.test.js
├── run-all.sh                     # Master test runner
└── artifacts/                     # Generated during test run
    ├── test-results.json
    ├── coverage-report.html
    └── database-schema-dump.sql
```

### 5. Load Tests
**Location:** `tests/load/`  
**Purpose:** Validate performance under load  
**Framework:** Artillery or k6  
**Target:** 1000 concurrent users, p95 < 500ms

**Example:**
```yaml
# tests/load/scenarios/normal-usage.yml
config:
  target: 'https://weighin-staging.example.com'
  phases:
    - duration: 60
      arrivalRate: 10
      name: "Warm up"
    - duration: 300
      arrivalRate: 50
      name: "Sustained load"
    - duration: 60
      arrivalRate: 100
      name: "Peak load"

scenarios:
  - name: "Browse and participate"
    flow:
      - get:
          url: "/sprint/{{ $randomString() }}"
      - think: 5
      - post:
          url: "/api/v1/participants"
          json:
            name: "{{ $randomString() }}"
      - think: 10
      - post:
          url: "/api/v1/topics"
          json:
            body: "{{ $randomString(300) }}"
```

### 6. Security Tests
**Location:** `tests/security/`  
**Purpose:** Identify vulnerabilities  
**Framework:** OWASP ZAP, npm audit, custom scripts  
**Frequency:** Every sprint

---

## Test Data Management

### Fixtures
**Location:** `tests/fixtures/`

Test data is stored as JSON files and loaded by test helpers:

```javascript
// tests/fixtures/sprints.json
{
  "active_sprint": {
    "title": "Active Test Sprint",
    "starts_at": "2026-03-01T00:00:00Z",
    "ends_at": "2026-04-01T00:00:00Z",
    "support_budget": 5
  },
  "closed_sprint": {
    "title": "Closed Test Sprint",
    "starts_at": "2026-01-01T00:00:00Z",
    "ends_at": "2026-02-01T00:00:00Z",
    "support_budget": 5
  }
}
```

### Test Helpers
**Location:** `tests/helpers/`

Reusable utilities for test setup and teardown:

```javascript
// tests/helpers/database.js
export const db = {
  async clean() {
    // Delete all test data
    await query('DELETE FROM support_allocations');
    await query('DELETE FROM participant_notes');
    await query('DELETE FROM topics');
    await query('DELETE FROM participants');
    await query('DELETE FROM sprints');
  },
  
  async seed(fixtureName) {
    const data = await loadFixture(fixtureName);
    // Insert test data
  },
  
  async snapshot() {
    // Create database snapshot for rollback
  }
};
```

### Mocks
**Location:** `tests/mocks/`

Mock external services to avoid costs and ensure deterministic tests:

```javascript
// tests/mocks/vertex-ai.js
export class MockVertexAI {
  async generateEmbedding(text) {
    // Return deterministic embedding based on text hash
    return Array(768).fill(0).map((_, i) => 
      Math.sin(hashCode(text) + i) / 2 + 0.5
    );
  }
  
  async detectDuplicates(newTopic, existingTopics) {
    // Simple keyword matching for tests
    return existingTopics
      .filter(topic => hasCommonWords(newTopic, topic.body))
      .map(topic => ({ topic, score: 0.85 }));
  }
}
```

---

## Test Execution

### Local Development

```bash
# Run all unit tests
npm run test:unit

# Run unit tests with coverage
npm run test:unit -- --coverage

# Run unit tests in watch mode
npm run test:unit -- --watch

# Run integration tests
npm run test:integration

# Run E2E tests (headless)
npm run test:e2e

# Run E2E tests (headed with video)
npm run test:e2e -- --headed --video

# Run specific test file
npm run test tests/unit/backend/services/pseudonym-generator.test.js
```

### UAT Execution

```bash
# Run all UAT tests for a sprint
cd tests/uat/sprint-1
./run-all.sh

# Run specific UAT test suite
npm test -- database-schema.test.js --verbose
```

### CI/CD Pipeline

```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npm run test:unit -- --coverage
      - uses: codecov/codecov-action@v3

  integration-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: google-github-actions/setup-gcloud@v1
      - name: Start Firestore Emulator
        run: |
          gcloud emulators firestore start --host-port=localhost:8080 &
          sleep 5
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npm run test:integration
        env:
          FIRESTORE_EMULATOR_HOST: localhost:8080

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npx playwright install
      - run: npm run test:e2e
      - uses: actions/upload-artifact@v3
        if: always()
        with:
          name: playwright-report
          path: playwright-report/
```

---

## Coverage Requirements

| Test Type | Minimum Coverage | Target Coverage |
|-----------|------------------|-----------------|
| Unit Tests | 70% | 80% |
| Integration Tests | 60% | 70% |
| E2E Tests | Critical paths only | All user journeys |
| UAT Tests | 100% of acceptance criteria | 100% |

### Coverage Reporting

```bash
# Generate coverage report
npm run test:unit -- --coverage

# View HTML report
open coverage/index.html

# Coverage is enforced in CI/CD
# Builds fail if coverage drops below minimum
```

---

## UAT Test Artifacts

Each UAT run generates artifacts for review:

### Required Artifacts

1. **test-results.json** - Machine-readable test results
   ```json
   {
     "timestamp": "2026-03-12T14:00:00Z",
     "sprint": "sprint-1",
     "summary": {
       "total": 28,
       "passed": 28,
       "failed": 0,
       "skipped": 0
     },
     "tests": [...]
   }
   ```

2. **test-log.txt** - Human-readable execution log
   ```
   [14:00:01] Starting UAT for Sprint 1
   [14:00:02] Running database-schema.test.js
   [14:00:03] ✓ Sprint table exists with correct columns
   [14:00:03] ✓ Participant table has foreign key to Sprint
   ...
   ```

3. **coverage-report.html** - Code coverage visualization

4. **screenshots/** - Visual evidence (for E2E tests)

5. **videos/** - Screen recordings (for E2E tests)

6. **performance-metrics.json** - Timing and performance data

### Artifact Storage

```
tests/uat/sprint-1/artifacts/
├── 2026-03-12-140000/           # Timestamped run
│   ├── test-results.json
│   ├── test-log.txt
│   ├── coverage-report.html
│   ├── screenshots/
│   └── videos/
└── latest/                       # Symlink to most recent
```

---

## Test Naming Conventions

### Unit Tests
```
{module-name}.test.js
{component-name}.test.jsx
```

Examples:
- `pseudonym-generator.test.js`
- `TopicCard.test.jsx`
- `auth-middleware.test.js`

### Integration Tests
```
{feature-name}.test.js
{api-endpoint}.test.js
```

Examples:
- `sprint-creation.test.js`
- `support-allocation.test.js`
- `email-verification.test.js`

### E2E Tests
```
{user-flow}.spec.js
```

Examples:
- `create-and-share-sprint.spec.js`
- `participant-identification.spec.js`
- `move-supports-between-topics.spec.js`

### UAT Tests
```
{feature-area}.test.js
{acceptance-criterion}.e2e.test.js
```

Examples:
- `database-schema.test.js`
- `sprint-lifecycle.test.js`
- `admin-access.e2e.test.js`

---

## Test Documentation

Each test file should include:

```javascript
/**
 * Tests for Pseudonym Generator Service
 * 
 * Validates:
 * - Pseudonym format (Adjective + Animal)
 * - Uniqueness within sprint
 * - Deterministic regeneration from seed
 * 
 * Related:
 * - Functional Spec: Section 4.4
 * - Data Model: Participant.pseudonym
 */

describe('Pseudonym Generator', () => {
  // Tests here
});
```

Each UAT folder should include:

```markdown
# Sprint 1 UAT - README

## Purpose
Validate foundation infrastructure and Firestore database schema.

## Prerequisites
- Python 3.11+
- Google Cloud SDK (gcloud)
- Firestore emulator
- Node.js 18+ (for test runner)

## How to Run
```bash
./run-all.sh
```

## Expected Results
- All 38 tests pass
- Coverage ≥ 80%
- Firestore schema matches specification

## Artifacts
- test-results.json
- coverage-report.html
- firestore-schema-export.json
- security-rules.txt
```

---

## Best Practices

### 1. Test Independence
- Each test should run independently
- No shared state between tests
- Clean up after each test

### 2. Deterministic Tests
- Use fixed seeds for random data
- Mock time-dependent functions
- Avoid flaky assertions

### 3. Fast Tests
- Unit tests: < 100ms each
- Integration tests: < 1s each
- E2E tests: < 30s each

### 4. Meaningful Assertions
```javascript
// Bad
expect(result).toBeTruthy();

// Good
expect(result.pseudonym).toMatch(/^[A-Z][a-z]+ [A-Z][a-z]+$/);
expect(result.pseudonym).toBe('Green Porcupine');
```

### 5. Test Organization
```javascript
describe('Support Allocation', () => {
  describe('adding supports', () => {
    it('allows adding 1 support to topic', () => {});
    it('allows adding 2 supports to topic', () => {});
    it('prevents adding 3 supports to same topic', () => {});
  });
  
  describe('removing supports', () => {
    it('returns support to budget when removed', () => {});
    it('updates topic count when removed', () => {});
  });
});
```

---

## Troubleshooting

### Tests Failing Locally But Passing in CI
- Check environment variables
- Verify database state
- Check for timezone issues
- Review test isolation

### Flaky E2E Tests
- Add explicit waits
- Use Playwright auto-waiting
- Check for race conditions
- Increase timeouts selectively

### Slow Test Suite
- Run tests in parallel
- Use test.only during development
- Optimize database seeding
- Mock external services

---

## Tools and Frameworks

| Purpose | Tool | Version |
|---------|------|---------|
| Unit Testing (Backend) | Jest | 29+ |
| Unit Testing (Frontend) | Vitest | 1+ |
| E2E Testing | Playwright | 1.40+ |
| API Testing | Supertest | 6+ |
| Load Testing | Artillery | 2+ |
| Security Scanning | OWASP ZAP | Latest |
| Coverage | Istanbul/c8 | Latest |
| Mocking | MSW | 2+ |

---

## Next Steps

1. Set up test infrastructure
2. Create test helpers and fixtures
3. Write unit tests alongside features
4. Build E2E test suite incrementally
5. Prepare UAT tests before each sprint ends
6. Review and refine based on learnings
