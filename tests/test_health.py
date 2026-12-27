from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_reports_a_running_database_as_up():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"database": "up"}


def test_health_reports_an_unreachable_database_as_down(monkeypatch):
    # Nothing listens on port 1, so the connection is really refused
    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres@localhost:1/postgres")

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"database": "down"}
