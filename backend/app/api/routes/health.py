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
