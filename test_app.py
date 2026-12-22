from datetime import datetime

from app import app


def test_root():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.json["service"] == "devops-health-api"
    assert response.json["status"] == "running"


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    timestamp = datetime.fromisoformat(response.json["timestamp"])
    assert timestamp.utcoffset() is not None
    assert timestamp.utcoffset().total_seconds() == 0


def test_unknown_endpoint():
    with app.test_client() as client:
        response = client.get("/missing")
        assert response.status_code == 404
