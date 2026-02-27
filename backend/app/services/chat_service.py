import uuid
from datetime import datetime
from typing import AsyncIterator

from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from app.core.llm.client import LLMClient
from app.core.llm.prompt_engine import PromptEngine
from app.core.rag.pipeline import RAGPipeline
from app.db.database import get_session
from app.db.models import ConversationDB, MessageDB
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

    async def process_message(self, request: ChatRequest) -> ChatResponse:
        """Full pipeline: RAG -> Prompt Assembly -> LLM -> Store."""
        async for session in get_session():
            conversation = await self._get_or_create_conversation(session, request)

            user_msg_id = str(uuid.uuid4())
            user_msg_db = MessageDB(
                id=user_msg_id,
                conversation_id=conversation.id,
                role=ChatMessageRole.USER.value,
                content=request.message,
            )
            session.add(user_msg_db)
            await session.commit()

            rag_result = self.rag.process(
                query=request.message,
                author_filter=request.persona.value,
            )

            history = await self._build_history(session, conversation.id)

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

            assistant_msg_id = str(uuid.uuid4())
            assistant_msg_db = MessageDB(
                id=assistant_msg_id,
                conversation_id=conversation.id,
                role=ChatMessageRole.ASSISTANT.value,
                content=response.content,
                persona=request.persona.value,
                references=rag_result["sources"],
            )
            session.add(assistant_msg_db)
            
            conversation.updated_at = datetime.utcnow()
            # Update title if it's the first message (or close to it)
            # We need to check message count. Since we just added 2, if count <= 2 it's new.
            # But counting is async. Let's just check if title is empty.
            if not conversation.title:
                conversation.title = request.message[:50]
            
            await session.commit()

            return ChatResponse(
                conversation_id=conversation.id,
                message=ChatMessage(
                    id=assistant_msg_id,
                    role=ChatMessageRole.ASSISTANT,
                    content=response.content,
                    persona=request.persona,
                    references=rag_result["sources"],
                    timestamp=assistant_msg_db.timestamp,
                ),
                sources=rag_result["sources"],
            )
        raise Exception("Database session error")

    async def process_message_stream(
        self, request: ChatRequest
    ) -> tuple[str, AsyncIterator[str], list[dict]]:
        """Streaming version: returns (conversation_id, content_stream, sources)."""
        async for session in get_session():
            conversation = await self._get_or_create_conversation(session, request)

            user_msg_id = str(uuid.uuid4())
            user_msg_db = MessageDB(
                id=user_msg_id,
                conversation_id=conversation.id,
                role=ChatMessageRole.USER.value,
                content=request.message,
            )
            session.add(user_msg_db)
            await session.commit()

            rag_result = self.rag.process(
                query=request.message,
                author_filter=request.persona.value,
            )

            history = await self._build_history(session, conversation.id)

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

            # We need to capture the full response to save it later.
            # But we return the stream immediately.
            # So we wrap the stream to accumulate content and save on completion.
            # However, `session` context manager will exit when this function returns.
            # This is tricky with `yield`.
            # We can't use `async for session in get_session()` here directly if we yield outside.
            # But `get_session` yields a session.
            # We can manually manage the session or use a callback.
            # Or better, we return a generator that handles the session internally?
            # No, `process_message_stream` returns `(id, stream, sources)`.
            # The stream is an AsyncIterator.
            
            # Solution: Create a separate async generator that manages the DB save at the end.
            async def wrapped_stream(inner_stream, conv_id, persona, sources):
                full_content = ""
                async for chunk in inner_stream:
                    full_content += chunk
                    yield chunk
                
                # Save assistant message after stream ends
                async for save_session in get_session():
                    assistant_msg_db = MessageDB(
                        id=str(uuid.uuid4()),
                        conversation_id=conv_id,
                        role=ChatMessageRole.ASSISTANT.value,
                        content=full_content,
                        persona=persona,
                        references=sources,
                    )
                    save_session.add(assistant_msg_db)
                    
                    # Update conversation timestamp
                    stmt = select(ConversationDB).where(ConversationDB.id == conv_id)
                    result = await save_session.execute(stmt)
                    conv = result.scalar_one_or_none()
                    if conv:
                        conv.updated_at = datetime.utcnow()
                        if not conv.title:
                             conv.title = request.message[:50]
                    
                    await save_session.commit()
                    break

            return conversation.id, wrapped_stream(stream, conversation.id, request.persona.value, rag_result["sources"]), rag_result["sources"]
        raise Exception("Database session error")

    async def list_conversations(self) -> list[Conversation]:
        async for session in get_session():
            stmt = select(ConversationDB).order_by(ConversationDB.updated_at.desc())
            result = await session.execute(stmt)
            conversations_db = result.scalars().all()
            
            return [
                Conversation(
                    id=c.id,
                    title=c.title,
                    persona=c.persona,
                    created_at=c.created_at,
                    updated_at=c.updated_at,
                    messages=[] # We don't load messages for list view
                )
                for c in conversations_db
            ]
        return []

    async def get_conversation(self, conversation_id: str) -> Conversation | None:
        async for session in get_session():
            stmt = select(ConversationDB).where(ConversationDB.id == conversation_id).options(selectinload(ConversationDB.messages))
            result = await session.execute(stmt)
            conv_db = result.scalar_one_or_none()
            
            if not conv_db:
                return None
            
            messages = [
                ChatMessage(
                    id=m.id,
                    role=ChatMessageRole(m.role),
                    content=m.content,
                    persona=m.persona,
                    references=m.references,
                    timestamp=m.timestamp,
                )
                for m in conv_db.messages
            ]
            # Sort messages by timestamp
            messages.sort(key=lambda x: x.timestamp)

            return Conversation(
                id=conv_db.id,
                title=conv_db.title,
                persona=conv_db.persona,
                created_at=conv_db.created_at,
                updated_at=conv_db.updated_at,
                messages=messages,
            )
        return None

    async def delete_conversation(self, conversation_id: str) -> bool:
        async for session in get_session():
            stmt = select(ConversationDB).where(ConversationDB.id == conversation_id)
            result = await session.execute(stmt)
            conv = result.scalar_one_or_none()
            
            if conv:
                await session.delete(conv)
                await session.commit()
                return True
            return False
        return False

    async def _get_or_create_conversation(self, session, request: ChatRequest) -> ConversationDB:
        if request.conversation_id:
            stmt = select(ConversationDB).where(ConversationDB.id == request.conversation_id)
            result = await session.execute(stmt)
            conv = result.scalar_one_or_none()
            if conv:
                return conv

        conv_id = request.conversation_id or str(uuid.uuid4())
        conv = ConversationDB(id=conv_id, persona=request.persona.value)
        session.add(conv)
        await session.commit()
        return conv

    async def _build_history(self, session, conversation_id: str) -> list[dict]:
        # Get last 10 messages
        stmt = select(MessageDB).where(MessageDB.conversation_id == conversation_id).order_by(MessageDB.timestamp.desc()).limit(10)
        result = await session.execute(stmt)
        messages = result.scalars().all()
        # Reverse back to chronological order
        messages.reverse()
        
        # Exclude the very last one if it's the user message we just added?
        # In process_message, we added user message first.
        # So we should exclude it from history passed to LLM if we want "history before this message".
        # Typically LLM takes (system, history, current_user_message).
        # So history should NOT include the current user message.
        
        # If we just added the user message, it is the last one.
        if messages and messages[-1].role == ChatMessageRole.USER.value:
            messages = messages[:-1]

        return [
            {"role": m.role, "content": m.content}
            for m in messages
        ]
