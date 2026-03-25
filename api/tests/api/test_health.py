from __future__ import annotations

from conftest import create_test_client


def test_health_endpoint() -> None:
    client = create_test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
