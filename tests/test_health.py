from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "autoops-monitor"


def test_agents_requires_api_key():
    response = client.get("/api/v1/agents")
    assert response.status_code == 401
