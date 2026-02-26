import pytest
import httpx

@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_sse_endpoint(client):
    async with client.stream("GET", "/health/sse-test") as response:
        assert response.status_code == 200
        assert "text/event-stream" in response.headers["content-type"]
        
        chunks = []
        async for chunk in response.aiter_lines():
            if chunk:
                chunks.append(chunk)
        
        assert len(chunks) > 0
        assert any("data: " in chunk for chunk in chunks)
