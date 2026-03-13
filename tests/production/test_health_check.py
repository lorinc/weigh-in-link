"""
Production Smoke Tests - Health Check

Non-destructive tests to verify production is operational.
"""

import os
import requests


PRODUCTION_URL = os.getenv("PRODUCTION_URL", "https://weighin.link")


class TestProductionHealth:
    """Smoke tests for production environment"""

    def test_health_endpoint_responds(self):
        """Health endpoint is accessible"""
        response = requests.get(f"{PRODUCTION_URL}/health", timeout=10)
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_status_endpoint_responds(self):
        """Status endpoint is accessible"""
        response = requests.get(f"{PRODUCTION_URL}/api/v1/status", timeout=10)
        assert response.status_code == 200
        assert response.json()["status"] == "running"

    def test_homepage_loads(self):
        """Homepage loads successfully"""
        response = requests.get(PRODUCTION_URL, timeout=10)
        assert response.status_code == 200
        assert "text/html" in response.headers.get("Content-Type", "")
