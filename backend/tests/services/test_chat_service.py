import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.chat_service import ChatService
from app.models.chat import ChatRequest, Persona


@pytest.fixture
def mock_rag_pipeline():
    pipeline = MagicMock()
    pipeline.process.return_value = {
        "context": "护城河是竞争优势...",
        "sources": [{"entry_id": "moat", "title": "护城河", "score": 0.9}],
        "num_results": 1,
    }
    return pipeline


@pytest.fixture
def mock_llm_client():
    client = MagicMock()
    client.chat = AsyncMock(
        return_value=MagicMock(content="巴菲特模拟回答", prompt_tokens=100, completion_tokens=50)
    )

    async def mock_stream(*args, **kwargs):
        for chunk in ["巴菲特", "模拟", "回答"]:
            yield chunk

    client.chat_stream = mock_stream
    return client


@pytest.fixture
def mock_prompt_engine():
    engine = MagicMock()
    engine.assemble.return_value = "你是巴菲特模拟器..."
    return engine


@pytest.fixture
def chat_service(mock_rag_pipeline, mock_llm_client, mock_prompt_engine):
    return ChatService(
        rag_pipeline=mock_rag_pipeline,
        llm_client=mock_llm_client,
        prompt_engine=mock_prompt_engine,
    )


@pytest.mark.asyncio
async def test_process_message(chat_service):
    request = ChatRequest(message="什么是护城河？", persona=Persona.BUFFETT)
    response = await chat_service.process_message(request)
    assert response.message.content == "巴菲特模拟回答"
    assert response.conversation_id


@pytest.mark.asyncio
async def test_conversation_history(chat_service):
    request = ChatRequest(message="什么是护城河？", persona=Persona.BUFFETT)
    response = await chat_service.process_message(request)

    conversations = await chat_service.list_conversations()
    assert len(conversations) >= 1
    conv_ids = [c.id for c in conversations]
    assert response.conversation_id in conv_ids


@pytest.mark.asyncio
async def test_continue_conversation(chat_service):
    request1 = ChatRequest(message="什么是护城河？", persona=Persona.BUFFETT)
    response1 = await chat_service.process_message(request1)

    request2 = ChatRequest(
        message="能举个例子吗？",
        persona=Persona.BUFFETT,
        conversation_id=response1.conversation_id,
    )
    response2 = await chat_service.process_message(request2)

    conv = await chat_service.get_conversation(response1.conversation_id)
    assert conv is not None
    assert len(conv.messages) == 4  # user + assistant + user + assistant
