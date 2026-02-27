import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_knowledge_topics_endpoint(client):
    response = client.get("/api/knowledge/topics")
    assert response.status_code == 200
    assert "tree" in response.json()


def test_knowledge_search_endpoint(client):
    response = client.get("/api/knowledge/search?q=投资")
    assert response.status_code == 200
    assert "results" in response.json()


def test_chat_conversations_endpoint(client):
    response = client.get("/api/chat/conversations")
    assert response.status_code == 200
    assert "conversations" in response.json()


def test_analysis_history_endpoint(client):
    response = client.get("/api/analysis/history")
    assert response.status_code == 200
    assert "reports" in response.json()
