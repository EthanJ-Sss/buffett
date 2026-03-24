from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse

from app.models.chat import ChatRequest
from app.core.llm.streaming import SSEFormatter
from app.services.chat_service import ChatService

router = APIRouter(prefix="/api/chat", tags=["chat"])


def get_chat_service():
    """Dependency — will be refactored to proper DI later."""
    # Lazy import and singleton pattern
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
        from app.core.llm.client import LLMProviderConfig
        fallback = LLMProviderConfig(
            api_key=settings.fallback_api_key,
            model=settings.fallback_model,
            base_url=settings.fallback_base_url,
            label="qwen-fallback",
        ) if settings.has_fallback else None
        llm_client = LLMClient(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url if settings.openai_base_url != "https://api.openai.com/v1" else None,
            fallback=fallback,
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
async def send_message(request: ChatRequest, service: ChatService = Depends(get_chat_service)):
    """Send a message with SSE streaming response."""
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
async def list_conversations(service: ChatService = Depends(get_chat_service)):
    conversations = await service.list_conversations()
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
async def get_conversation(conversation_id: str, service: ChatService = Depends(get_chat_service)):
    conv = await service.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv.model_dump()


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, service: ChatService = Depends(get_chat_service)):
    deleted = await service.delete_conversation(conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"deleted": True}
