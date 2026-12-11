"""Round-trip test runs only when DATABASE_URL is configured.

GitHub Actions provides an isolated PostgreSQL service for this test.
"""
import os
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from energy_storage.api import app

pytestmark = pytest.mark.skipif(
    not os.getenv("DATABASE_URL"), reason="No test PostgreSQL database configured"
)


def test_dispatch_result_round_trip():
    client = TestClient(app)
    created = client.post("/api/dispatch", json={
        "prices": [10, 100],
        "battery": {
            "capacity_mwh": 10, "power_mw": 5,
            "efficiency": 1, "initial_mwh": 0,
            "degradation_cost": 0,
        },
    })
    assert created.status_code == 200, created.text
    data = created.json()
    run_id = data["run_id"]
    UUID(run_id)
    assert data["net_revenue_usd"] == pytest.approx(450)

    fetched = client.get(f"/api/runs/{run_id}")
    assert fetched.status_code == 200, fetched.text
    stored = fetched.json()
    assert stored["net_revenue_usd"] == pytest.approx(450)
    assert stored["schedule"] == data["schedule"]
