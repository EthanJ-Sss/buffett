import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, AsyncMock

from app.main import app
from app.api.routes.chat import get_chat_service
from app.models.chat import ChatResponse, ChatMessage, ChatMessageRole, Persona


@pytest.fixture
def mock_chat_service():
    service = MagicMock()
    
    # Mock process_message_stream
    async def mock_stream(*args, **kwargs):
        conversation_id = "test-conv-id"
        sources = [{"entry_id": "test", "title": "Test Source", "score": 0.9}]
        
        async def content_stream():
            yield "Test response"
            
        return conversation_id, content_stream(), sources
        
    service.process_message_stream = AsyncMock(side_effect=mock_stream)
    
    # Mock list_conversations (must be AsyncMock since it's an async method)
    mock_conv = MagicMock()
    mock_conv.id = "test-conv-id"
    mock_conv.title = "Test Conversation"
    mock_conv.persona = Persona.BUFFETT
    mock_conv.messages = []
    mock_conv.updated_at.isoformat.return_value = "2023-01-01T00:00:00"
    service.list_conversations = AsyncMock(return_value=[mock_conv])
    
    return service


@pytest.fixture
def client(mock_chat_service):
    app.dependency_overrides[get_chat_service] = lambda: mock_chat_service
    return TestClient(app)


def test_send_message(client):
    response = client.post(
        "/api/chat/message",
        json={"message": "Hello", "persona": "buffett"}
    )
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    # We can't easily parse the stream in this simple test, but status 200 is good


def test_list_conversations(client):
    response = client.get("/api/chat/conversations")
    assert response.status_code == 200
    data = response.json()
    assert "conversations" in data
    assert len(data["conversations"]) == 1
    assert data["conversations"][0]["id"] == "test-conv-id"
