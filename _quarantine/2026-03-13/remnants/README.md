# Quarantined Remnants - March 13, 2026

## Files Moved

### Documentation Remnants
- `REORGANIZATION_SUMMARY.md` - Historical reorganization summary (superseded by tests/README.md)
- `QUICK_TEST_GUIDE.md` - Quick test guide (superseded by tests/README.md)
- `src/backend/README.md` - Backend-specific README (redundant)

### Configuration Remnants
- `src/backend/.env.test` - Old test environment config (uses PostgreSQL, not Firestore)
- `src/backend/pyproject.toml` - Ruff configuration (can be moved to root if needed)

## Reason for Quarantine

These files are remnants from the test reorganization and contain:
- Historical documentation that has been superseded
- Configuration for old database setup (PostgreSQL instead of Firestore)
- Redundant documentation

## Recovery

If any of these files are needed, they can be restored from this quarantine folder.

---
**Date**: March 13, 2026
**Reason**: Cleanup of unused/remnant files after test reorganization
