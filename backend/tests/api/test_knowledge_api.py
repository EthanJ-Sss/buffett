import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_get_topics(client):
    response = await client.get("/api/knowledge/topics")
    assert response.status_code == 200
    data = response.json()
    assert "tree" in data


@pytest.mark.asyncio
async def test_search(client):
    response = await client.get("/api/knowledge/search?q=护城河")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "query" in data
