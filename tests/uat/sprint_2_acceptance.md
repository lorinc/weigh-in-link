# Sprint 2 - User Acceptance Test Checklist

## Overview
Sprint 2 delivers the sprint creation UI, admin dashboard, and lifecycle management.

## Acceptance Criteria

### Sprint Creation Form
- [ ] Form loads with all required fields
- [ ] Title field has character counter (0-100)
- [ ] Welcome message field has character counter (0-500)
- [ ] Date pickers work correctly
- [ ] Support budget dropdown (1-10)
- [ ] Email verification checkbox
- [ ] Required field validation works
- [ ] Character counters update in real-time
- [ ] Date validation (end after start) works
- [ ] Form submission creates sprint successfully

### Confirmation Screen
- [ ] Success message displays
- [ ] Sprint ID shown
- [ ] Public URL displayed and copyable
- [ ] Admin URL displayed and copyable
- [ ] Copy to clipboard works
- [ ] Toast notification shows on copy
- [ ] Sprint details displayed correctly
- [ ] "Go to Admin Dashboard" link works
- [ ] "Create Another Sprint" link works

### Admin Dashboard
- [ ] Admin URL authenticates correctly
- [ ] Invalid admin token returns 403
- [ ] Dashboard displays sprint title
- [ ] Stats section shows: participants, topics, supports, time remaining
- [ ] Sprint configuration section visible
- [ ] Sprint ID, support budget, dates displayed
- [ ] Sprint state (scheduled/active/closed) shown correctly
- [ ] "Edit Sprint" link visible and works
- [ ] "View Public Page" link visible
- [ ] "Copy Public Link" button works

### Sprint Editing
- [ ] Edit page loads with current sprint data
- [ ] Form pre-filled with existing values
- [ ] Can update title
- [ ] Can update welcome message
- [ ] Can update dates (if before start)
- [ ] Cannot edit after sprint starts (locked)
- [ ] Save changes updates sprint
- [ ] Cancel returns to dashboard

### Lifecycle Management
- [ ] Sprint state transitions: scheduled → active → closed
- [ ] State updates automatically based on dates
- [ ] Dashboard reflects current state
- [ ] Actions disabled when appropriate (e.g., edit after start)

## Test Execution

### Prerequisites
1. Staging environment deployed
2. Backend server running
3. Playwright installed

### Run Tests
```bash
export STAGING_URL="https://weighin-link-staging-xyz.run.app"
cd tests/staging
./run_staging_tests.sh e2e
```

### Expected Results
- All E2E tests pass (100%)
- No browser errors
- UI renders correctly
- All user flows complete successfully

## Manual Testing

### Sprint Creation Flow
1. Navigate to homepage
2. Fill out sprint creation form
3. Submit form
4. Verify confirmation screen
5. Click "Go to Admin Dashboard"
6. Verify dashboard loads

### Admin Access Flow
1. Copy admin URL from confirmation
2. Open in new incognito window
3. Verify authentication works
4. Test all dashboard features
5. Try invalid admin token (should fail)

## Sign-off

- [ ] All acceptance criteria met
- [ ] E2E tests executed successfully
- [ ] Manual testing completed
- [ ] No critical issues found
- [ ] Ready for Sprint 3

**Tested by**: _________________  
**Date**: _________________  
**Signature**: _________________
