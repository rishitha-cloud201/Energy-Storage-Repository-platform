"""Contract and boundary checks for the public API."""
from fastapi.testclient import TestClient

from energy_storage.api import app

client = TestClient(app)


def test_health_contract():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_explicit_prices_reject_non_finite_values():
    response = client.post("/api/dispatch", json={"prices": [10, "NaN"]})
    assert response.status_code == 422


def test_reject_initial_charge_above_capacity():
    response = client.post("/api/dispatch", json={
        "prices": [20, 30],
        "battery": {"capacity_mwh": 2, "initial_mwh": 3},
    })
    assert response.status_code == 422


def test_risk_rejects_explicit_prices():
    response = client.post("/api/risk", json={"prices": [10, 20], "scenarios": 2})
    assert response.status_code == 422


def test_risk_is_reproducible():
    payload = {"hours": 4, "scenarios": 3, "seed": 72}
    first = client.post("/api/risk", json=payload)
    second = client.post("/api/risk", json=payload)
    assert first.status_code == 200
    assert first.json() == second.json()


def test_unknown_run_is_not_found_without_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    response = client.get("/api/runs/00000000-0000-0000-0000-000000000001")
    assert response.status_code == 404
