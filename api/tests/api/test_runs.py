from __future__ import annotations

from conftest import create_test_client


def test_manual_run_creates_monitor_run() -> None:
    client = create_test_client()
    response = client.post("/api/v1/runs", json={"triggerType": "manual"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["triggerType"] == "manual"
    assert payload["status"] in {"completed", "partial"}
