"""Tests for health check endpoints."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.unit
class TestHealthEndpoints:
    """Test health check endpoints."""

    def test_health_check_success(self, client: TestClient) -> None:
        """Test general health check endpoint returns 200."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert data["version"] is not None
        assert data["environment"] is not None

    def test_health_check_has_dependencies(self, client: TestClient) -> None:
        """Test health check includes dependency status."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "dependencies" in data

    def test_readiness_probe(self, client: TestClient) -> None:
        """Test Kubernetes readiness probe."""
        response = client.get("/api/v1/health/ready")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"

    def test_liveness_probe(self, client: TestClient) -> None:
        """Test Kubernetes liveness probe."""
        response = client.get("/api/v1/health/live")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "live"

    def test_info_endpoint(self, client: TestClient) -> None:
        """Test application info endpoint."""
        response = client.get("/api/v1/info")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "environment" in data
