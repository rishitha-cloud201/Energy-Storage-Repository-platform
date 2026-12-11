from fastapi.testclient import TestClient
from energy_storage.api import app

client = TestClient(app)


def test_dispatch(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    response = client.post("/api/dispatch", json={"prices": [10, 100]})
    assert response.status_code == 200
    assert len(response.json()["schedule"]) == 2


def test_invalid_battery():
    assert client.post("/api/dispatch", json={"battery": {"initial_mwh": 100}}).status_code == 422


def test_risk():
    response = client.post("/api/risk", json={"hours": 4, "scenarios": 2})
    assert response.status_code == 200
    assert len(response.json()["revenues_usd"]) == 2
