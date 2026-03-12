import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_sse_endpoint(client):
    with client.stream("GET", "/health/sse-test") as response:
        assert response.status_code == 200
        assert "text/event-stream" in response.headers["content-type"]

        chunks = []
        for chunk in response.iter_lines():
            if chunk:
                chunks.append(chunk)

        assert len(chunks) > 0
        assert any("data: " in chunk for chunk in chunks)
