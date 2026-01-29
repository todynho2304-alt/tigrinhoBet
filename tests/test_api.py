import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from app.main import app


def test_today_endpoint():
    client = TestClient(app)
    response = client.post("/admin/run-job", headers={"X-Admin-Token": "test-token"})
    assert response.status_code == 200

    response = client.get("/today")
    assert response.status_code == 200
    payload = response.json()
    assert "matches" in payload
