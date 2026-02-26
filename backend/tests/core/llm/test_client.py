import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.core.llm.client import LLMClient, LLMResponse


@pytest.fixture
def llm_client():
    return LLMClient(api_key="test-key", model="gpt-4")


@pytest.mark.asyncio
async def test_build_messages(llm_client):
    messages = llm_client.build_messages(
        system_prompt="You are a helpful assistant.",
        user_message="Hello",
        conversation_history=[
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello!"},
        ],
    )
    assert messages[0]["role"] == "system"
    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"] == "Hello"


@pytest.mark.asyncio
async def test_chat_returns_response(llm_client):
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "Test response"
    mock_response.usage.prompt_tokens = 10
    mock_response.usage.completion_tokens = 5
    mock_response.model = "gpt-4"

    with patch.object(
        llm_client.client.chat.completions,
        "create",
        new_callable=AsyncMock,
        return_value=mock_response,
    ):
        result = await llm_client.chat(
            system_prompt="test",
            user_message="test",
        )
        assert isinstance(result, LLMResponse)
        assert result.content == "Test response"
