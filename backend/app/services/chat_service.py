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
            user_message=request.message,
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
