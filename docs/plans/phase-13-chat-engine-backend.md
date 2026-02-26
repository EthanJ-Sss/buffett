# Phase 13: 对话引擎后端服务

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现投资建议对话的后端服务，包含意图识别、知识检索、上下文组装、流式生成和对话管理。

**预估时间:** 1天

**依赖:** Phase 7（RAG 引擎）, Phase 8（LLM 客户端）, Phase 9（Prompt 引擎）

---

## 交付物

- [x] ChatService 完成（端到端对话流程）
- [x] 对话历史管理（内存存储，后续 Phase 20 迁移到 SQLite）
- [x] 流式 SSE 对话 API 端点完成
- [x] 对话列表/详情/删除 API 完成
- [x] 单元测试和集成测试通过

---

## Task 1: 对话数据模型

**Files:**
- Create: `backend/app/models/chat.py`

**Step 1: 定义对话模型**

```python
# backend/app/models/chat.py
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Persona(str, Enum):
    BUFFETT = "buffett"
    MUNGER = "munger"


class ChatMessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    id: str = ""
    role: ChatMessageRole
    content: str
    persona: Persona | None = None
    references: list[dict] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    id: str
    title: str = ""
    persona: Persona = Persona.BUFFETT
    messages: list[ChatMessage] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    message: str
    persona: Persona = Persona.BUFFETT
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    message: ChatMessage
    sources: list[dict] = []
```

---

## Task 2: ChatService 核心逻辑

**Files:**
- Create: `backend/app/services/chat_service.py`
- Test: `backend/tests/services/test_chat_service.py`

**Step 1: 编写测试**

```python
# backend/tests/services/test_chat_service.py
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

    conversations = chat_service.list_conversations()
    assert len(conversations) == 1
    assert conversations[0].id == response.conversation_id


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

    conv = chat_service.get_conversation(response1.conversation_id)
    assert len(conv.messages) == 4  # user + assistant + user + assistant
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 ChatService**

```python
# backend/app/services/chat_service.py
import uuid
from datetime import datetime
from typing import AsyncIterator

from app.core.llm.client import LLMClient
from app.core.llm.prompt_engine import PromptEngine
from app.core.rag.pipeline import RAGPipeline
from app.models.chat import (
    ChatMessage,
    ChatMessageRole,
    ChatRequest,
    ChatResponse,
    Conversation,
)


class ChatService:
    def __init__(
        self,
        rag_pipeline: RAGPipeline,
        llm_client: LLMClient,
        prompt_engine: PromptEngine,
    ):
        self.rag = rag_pipeline
        self.llm = llm_client
        self.prompt_engine = prompt_engine
        self._conversations: dict[str, Conversation] = {}

    async def process_message(self, request: ChatRequest) -> ChatResponse:
        """Full pipeline: RAG -> Prompt Assembly -> LLM -> Store."""
        conversation = self._get_or_create_conversation(request)

        user_msg = ChatMessage(
            id=str(uuid.uuid4()),
            role=ChatMessageRole.USER,
            content=request.message,
        )
        conversation.messages.append(user_msg)

        rag_result = self.rag.process(
            query=request.message,
            author_filter=request.persona.value,
        )

        history = self._build_history(conversation)

        system_prompt = self.prompt_engine.assemble(
            persona=request.persona.value,
            rag_context=rag_result["context"],
            user_message=request.message,
        )

        response = await self.llm.chat(
            system_prompt=system_prompt,
            user_message=request.message,
            conversation_history=history,
        )

        assistant_msg = ChatMessage(
            id=str(uuid.uuid4()),
            role=ChatMessageRole.ASSISTANT,
            content=response.content,
            persona=request.persona,
            references=rag_result["sources"],
        )
        conversation.messages.append(assistant_msg)
        conversation.updated_at = datetime.utcnow()

        if not conversation.title and len(conversation.messages) <= 2:
            conversation.title = request.message[:50]

        return ChatResponse(
            conversation_id=conversation.id,
            message=assistant_msg,
            sources=rag_result["sources"],
        )

    async def process_message_stream(
        self, request: ChatRequest
    ) -> tuple[str, AsyncIterator[str], list[dict]]:
        """Streaming version: returns (conversation_id, content_stream, sources)."""
        conversation = self._get_or_create_conversation(request)

        user_msg = ChatMessage(
            id=str(uuid.uuid4()),
            role=ChatMessageRole.USER,
            content=request.message,
        )
        conversation.messages.append(user_msg)

        rag_result = self.rag.process(
            query=request.message,
            author_filter=request.persona.value,
        )

        history = self._build_history(conversation)

        system_prompt = self.prompt_engine.assemble(
            persona=request.persona.value,
            rag_context=rag_result["context"],
        )

        stream = self.llm.chat_stream(
            system_prompt=system_prompt,
            user_message=request.message,
            conversation_history=history,
        )

        return conversation.id, stream, rag_result["sources"]

    def list_conversations(self) -> list[Conversation]:
        return sorted(
            self._conversations.values(),
            key=lambda c: c.updated_at,
            reverse=True,
        )

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        return self._conversations.get(conversation_id)

    def delete_conversation(self, conversation_id: str) -> bool:
        return self._conversations.pop(conversation_id, None) is not None

    def _get_or_create_conversation(self, request: ChatRequest) -> Conversation:
        if request.conversation_id and request.conversation_id in self._conversations:
            return self._conversations[request.conversation_id]

        conv_id = request.conversation_id or str(uuid.uuid4())
        conversation = Conversation(id=conv_id, persona=request.persona)
        self._conversations[conv_id] = conversation
        return conversation

    def _build_history(self, conversation: Conversation) -> list[dict]:
        recent = conversation.messages[-10:]  # last 5 rounds
        return [
            {"role": m.role.value, "content": m.content}
            for m in recent[:-1]  # exclude the latest user message
        ]
```

**Step 4: 运行测试**

```bash
pytest tests/services/test_chat_service.py -v
# Expected: 3 passed
```

---

## Task 3: 对话 API 路由

**Files:**
- Create: `backend/app/api/routes/chat.py`
- Test: `backend/tests/api/test_chat_api.py`

**Step 1: 实现对话路由**

```python
# backend/app/api/routes/chat.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models.chat import ChatRequest
from app.core.llm.streaming import SSEFormatter

router = APIRouter(prefix="/api/chat", tags=["chat"])


def get_chat_service():
    """Dependency — will be refactored to proper DI later."""
    # Lazy import and singleton pattern
    from app.services.chat_service import ChatService
    from app.core.rag.pipeline import RAGPipeline
    from app.core.rag.retriever import RAGRetriever
    from app.core.rag.indexer import KnowledgeIndexer
    from app.core.llm.client import LLMClient
    from app.core.llm.prompt_engine import PromptEngine
    from app.core.llm.prompt_loader import PromptLoader
    from app.config import settings

    if not hasattr(get_chat_service, "_instance"):
        indexer = KnowledgeIndexer(
            knowledge_path=settings.knowledge_base_path,
            chroma_path=settings.chromadb_path,
        )
        retriever = RAGRetriever(indexer=indexer)
        rag_pipeline = RAGPipeline(retriever=retriever)
        llm_client = LLMClient(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url if settings.openai_base_url != "https://api.openai.com/v1" else None,
        )
        prompt_loader = PromptLoader(
            f"{settings.knowledge_base_path}/prompts"
        )
        prompt_engine = PromptEngine(prompt_loader=prompt_loader)
        get_chat_service._instance = ChatService(
            rag_pipeline=rag_pipeline,
            llm_client=llm_client,
            prompt_engine=prompt_engine,
        )
    return get_chat_service._instance


@router.post("/message")
async def send_message(request: ChatRequest):
    """Send a message with SSE streaming response."""
    service = get_chat_service()

    async def generate():
        try:
            conv_id, stream, sources = await service.process_message_stream(request)
            yield SSEFormatter.format_metadata({"conversation_id": conv_id})
            yield SSEFormatter.format_sources(sources)

            full_content = ""
            async for chunk in stream:
                full_content += chunk
                yield SSEFormatter.format_chunk(chunk)

            yield SSEFormatter.format_done()
        except Exception as e:
            yield SSEFormatter.format_error(str(e))

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@router.get("/conversations")
async def list_conversations():
    service = get_chat_service()
    conversations = service.list_conversations()
    return {
        "conversations": [
            {
                "id": c.id,
                "title": c.title,
                "persona": c.persona.value,
                "message_count": len(c.messages),
                "updated_at": c.updated_at.isoformat(),
            }
            for c in conversations
        ]
    }


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    service = get_chat_service()
    conv = service.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv.model_dump()


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    service = get_chat_service()
    deleted = service.delete_conversation(conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"deleted": True}
```

**Step 2: 在 `main.py` 中注册路由**

```python
from app.api.routes.chat import router as chat_router
app.include_router(chat_router)
```

---

## Task 4: 提交

```bash
git add .
git commit -m "feat: phase 13 - chat engine backend with RAG, streaming SSE, and conversation management"
```

---

## Review 检查清单

- [ ] 对话流程端到端正常：用户输入 → RAG → Prompt → LLM → 响应
- [ ] 流式 SSE 输出格式正确
- [ ] 对话历史正确维护和限制
- [ ] 人格切换（巴菲特/芒格）影响 Prompt 和 RAG 过滤
- [ ] 对话 CRUD API 全部正常
- [ ] 错误通过 SSE 正确传递
- [ ] 所有测试通过
