#!/bin/bash

# Sprint 1 UAT - Test Runner
# Executes all UAT tests and generates artifacts

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
TIMESTAMP=$(date +"%Y-%m-%d-%H%M%S")
ARTIFACTS_DIR="artifacts/${TIMESTAMP}"
LATEST_DIR="artifacts/latest"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Sprint 1 UAT - Firestore Schema${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Create artifacts directory
echo -e "${YELLOW}Creating artifacts directory...${NC}"
mkdir -p "${ARTIFACTS_DIR}"
rm -rf "${LATEST_DIR}"
ln -s "${TIMESTAMP}" "${LATEST_DIR}"

# Start test log
LOG_FILE="${ARTIFACTS_DIR}/test-log.txt"
echo "[$(date)] Starting Sprint 1 UAT" > "${LOG_FILE}"

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"
echo "[$(date)] Checking prerequisites" >> "${LOG_FILE}"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}✗ Node.js not found${NC}"
    echo "[$(date)] ERROR: Node.js not found" >> "${LOG_FILE}"
    exit 1
fi
echo -e "${GREEN}✓ Node.js $(node --version)${NC}"
echo "[$(date)] Node.js $(node --version)" >> "${LOG_FILE}"

# Check .env.test
if [ ! -f ".env.test" ]; then
    echo -e "${RED}✗ .env.test not found${NC}"
    echo "[$(date)] ERROR: .env.test not found" >> "${LOG_FILE}"
    exit 1
fi
echo -e "${GREEN}✓ .env.test found${NC}"
echo "[$(date)] .env.test found" >> "${LOG_FILE}"

# Check GCP credentials or emulator
set -a  # Mark all variables for export
source .env.test
set +a  # Stop marking variables for export
if [ -z "$FIRESTORE_EMULATOR_HOST" ] && [ -z "$GOOGLE_APPLICATION_CREDENTIALS" ]; then
    echo -e "${YELLOW}⚠ Warning: Neither FIRESTORE_EMULATOR_HOST nor GOOGLE_APPLICATION_CREDENTIALS set${NC}"
    echo -e "${YELLOW}⚠ Tests will attempt to use Application Default Credentials${NC}"
    echo "[$(date)] Warning: Using Application Default Credentials" >> "${LOG_FILE}"
else
    if [ -n "$FIRESTORE_EMULATOR_HOST" ]; then
        echo -e "${GREEN}✓ Using Firestore Emulator at ${FIRESTORE_EMULATOR_HOST}${NC}"
        echo "[$(date)] Using Firestore Emulator" >> "${LOG_FILE}"
    else
        echo -e "${GREEN}✓ Using service account credentials${NC}"
        echo "[$(date)] Using service account credentials" >> "${LOG_FILE}"
    fi
fi

echo ""

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    echo "[$(date)] Installing dependencies" >> "${LOG_FILE}"
    npm install >> "${LOG_FILE}" 2>&1
    echo -e "${GREEN}✓ Dependencies installed${NC}"
    echo ""
fi

# Run test suites
echo -e "${YELLOW}Running test suites...${NC}"
echo "[$(date)] Running test suites" >> "${LOG_FILE}"
echo ""

# Run tests with coverage
npm test -- --coverage --json --outputFile="${ARTIFACTS_DIR}/test-results.json" 2>&1 | tee -a "${LOG_FILE}"

TEST_EXIT_CODE=${PIPESTATUS[0]}

echo ""

# Copy coverage report
if [ -d "coverage" ]; then
    echo -e "${YELLOW}Copying coverage report...${NC}"
    cp -r coverage "${ARTIFACTS_DIR}/coverage-report"
    echo -e "${GREEN}✓ Coverage report copied${NC}"
fi

# Generate summary
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}UAT Summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

if [ ${TEST_EXIT_CODE} -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    echo "[$(date)] All tests passed" >> "${LOG_FILE}"
    
    echo ""
    echo "Artifacts saved to:"
    echo "  ${ARTIFACTS_DIR}/"
    echo ""
    echo "View coverage report:"
    echo "  open ${ARTIFACTS_DIR}/coverage-report/index.html"
    echo ""
    
    exit 0
else
    echo -e "${RED}✗ Some tests failed${NC}"
    echo "[$(date)] Tests failed with exit code ${TEST_EXIT_CODE}" >> "${LOG_FILE}"
    
    echo ""
    echo "Review logs at:"
    echo "  ${LOG_FILE}"
    echo ""
    
    exit 1
fi
