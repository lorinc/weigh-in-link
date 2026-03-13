"""
Sprint 1 UAT - API Health Checks

Validates that the API is running and responding correctly:
- Health check endpoint
- Status endpoint
- Error handling
- Response formats

Related:
- Architecture: docs/specs/architecture_gcp.md
- Roadmap: Sprint 1 acceptance criteria
"""

import os
import pytest
import requests


API_BASE_URL = os.getenv("STAGING_URL", "http://localhost:8000")


class TestAPIHealthChecks:
    """Test API health and status endpoints"""

    def test_health_returns_200(self):
        """Health endpoint returns 200 status code"""
        response = requests.get(f"{API_BASE_URL}/health")
        assert response.status_code == 200

    def test_health_returns_correct_json(self):
        """Health endpoint returns correct JSON format"""
        response = requests.get(f"{API_BASE_URL}/health")
        assert response.status_code == 200
        assert "application/json" in response.headers.get("Content-Type", "")
        
        data = response.json()
        assert "status" in data
        assert data["status"] == "ok"

    def test_status_returns_system_info(self):
        """Status endpoint returns system information"""
        response = requests.get(f"{API_BASE_URL}/api/v1/status")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data
        assert "environment" in data
        assert "version" in data

    def test_status_includes_database_connectivity(self):
        """Status endpoint includes database connectivity status"""
        response = requests.get(f"{API_BASE_URL}/api/v1/status")
        assert response.status_code == 200
        
        data = response.json()
        # Status should be 'running' if database is accessible
        assert data["status"] == "running"

    def test_invalid_route_returns_404(self):
        """Invalid routes return 404"""
        response = requests.get(f"{API_BASE_URL}/api/v1/nonexistent-endpoint")
        assert response.status_code == 404
