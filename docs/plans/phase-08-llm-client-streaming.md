# Phase 8: OpenAI LLM 客户端与流式输出

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 封装 OpenAI GPT API 客户端，支持流式输出 (SSE) 和非流式调用，提供统一的 LLM 调用接口。

**预估时间:** 1天

**依赖:** Phase 1（项目脚手架）

**可并行:** 与 Phase 6（ChromaDB）同时进行

---

## 交付物

- [x] OpenAI 客户端封装完成（支持流式/非流式）
- [x] SSE 流式响应适配器完成
- [x] 错误处理与重试机制完成
- [x] 单元测试全部通过

---

## Task 1: LLM 客户端封装

**Files:**
- Create: `backend/app/core/llm/client.py`
- Test: `backend/tests/core/llm/test_client.py`

**Step 1: 编写测试**

```python
# backend/tests/core/llm/test_client.py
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 LLM 客户端**

```python
# backend/app/core/llm/client.py
from dataclasses import dataclass
from typing import AsyncIterator

from openai import AsyncOpenAI


@dataclass
class LLMResponse:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""


class LLMClient:
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4",
        base_url: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    def build_messages(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
    ) -> list[dict]:
        messages = [{"role": "system", "content": system_prompt}]
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_message})
        return messages

    async def chat(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> LLMResponse:
        """Non-streaming chat completion."""
        messages = self.build_messages(
            system_prompt, user_message, conversation_history
        )
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or self.temperature,
            max_tokens=max_tokens or self.max_tokens,
            stream=False,
        )
        choice = response.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
            model=response.model,
        )

    async def chat_stream(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """Streaming chat completion, yields content chunks."""
        messages = self.build_messages(
            system_prompt, user_message, conversation_history
        )
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or self.temperature,
            max_tokens=max_tokens or self.max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
```

**Step 4: 运行测试**

```bash
pytest tests/core/llm/test_client.py -v
# Expected: 2 passed
```

---

## Task 2: SSE 流式响应适配器

**Files:**
- Create: `backend/app/core/llm/streaming.py`
- Test: `backend/tests/core/llm/test_streaming.py`

**Step 1: 编写测试**

```python
# backend/tests/core/llm/test_streaming.py
import pytest
from app.core.llm.streaming import SSEFormatter


def test_format_sse_data():
    formatted = SSEFormatter.format_data({"content": "hello"})
    assert formatted.startswith("data: ")
    assert formatted.endswith("\n\n")


def test_format_sse_done():
    formatted = SSEFormatter.format_done()
    assert "done" in formatted.lower() or "[DONE]" in formatted


def test_format_sse_error():
    formatted = SSEFormatter.format_error("Something went wrong")
    assert "error" in formatted
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 SSE 格式化器**

```python
# backend/app/core/llm/streaming.py
import json


class SSEFormatter:
    @staticmethod
    def format_data(data: dict) -> str:
        return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    @staticmethod
    def format_done() -> str:
        return "data: [DONE]\n\n"

    @staticmethod
    def format_error(message: str) -> str:
        return f"data: {json.dumps({'error': message}, ensure_ascii=False)}\n\n"

    @staticmethod
    def format_chunk(content: str) -> str:
        return SSEFormatter.format_data({"content": content})

    @staticmethod
    def format_sources(sources: list[dict]) -> str:
        return SSEFormatter.format_data({"sources": sources})

    @staticmethod
    def format_metadata(metadata: dict) -> str:
        return SSEFormatter.format_data({"metadata": metadata})
```

**Step 4: 运行测试**

```bash
pytest tests/core/llm/test_streaming.py -v
# Expected: 3 passed
```

---

## Task 3: FastAPI SSE 端点示例

**Files:**
- Create: `backend/app/api/routes/health.py` (将 health check 移出 main.py，并添加 SSE 测试端点)

**Step 1: 创建路由文件**

```python
# backend/app/api/routes/health.py
import asyncio

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.llm.streaming import SSEFormatter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    return {"status": "ok"}


@router.get("/health/sse-test")
async def sse_test():
    """Test endpoint to verify SSE streaming works."""
    async def generate():
        for word in ["Hello", " ", "World", "!"]:
            yield SSEFormatter.format_chunk(word)
            await asyncio.sleep(0.1)
        yield SSEFormatter.format_done()

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
```

**Step 2: 更新 `backend/app/main.py` 注册路由**

```python
# 在 main.py 中添加
from app.api.routes.health import router as health_router
app.include_router(health_router)
```

---

## Task 4: 提交

```bash
git add .
git commit -m "feat: phase 8 - OpenAI LLM client with streaming SSE support"
```

---

## Review 检查清单

- [ ] LLM 客户端支持流式和非流式两种模式
- [ ] 消息构建正确（system -> history -> user）
- [ ] SSE 格式符合规范（`data: ...\n\n`）
- [ ] 错误信息通过 SSE 正确传递
- [ ] `/health/sse-test` 端点可验证流式输出
- [ ] 所有测试通过
