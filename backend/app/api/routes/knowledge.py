from fastapi import APIRouter, Query, HTTPException

from app.models.api_responses import (
    TopicTreeResponse,
    TopicDetailResponse,
    SearchResponse,
    QuoteListResponse,
    CaseListResponse,
    TimelineResponse,
    MentalModelListResponse,
)

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


def get_knowledge_service():
    """Dependency injection for KnowledgeService."""
    from app.config import settings
    from app.services.knowledge_loader import KnowledgeLoader
    from app.core.rag.indexer import KnowledgeIndexer
    from app.services.knowledge_service import KnowledgeService

    loader = KnowledgeLoader(settings.knowledge_base_path)
    indexer = KnowledgeIndexer(
        knowledge_path=settings.knowledge_base_path,
        chroma_path=settings.chromadb_path,
    )
    return KnowledgeService(loader=loader, indexer=indexer)


@router.get("/topics", response_model=TopicTreeResponse)
async def get_topics():
    service = get_knowledge_service()
    tree = service.get_topic_tree()
    return TopicTreeResponse(tree=tree)


@router.get("/topics/{topic_id}")
async def get_topic_detail(topic_id: str):
    service = get_knowledge_service()
    detail = service.get_topic_detail(topic_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Topic not found")
    return detail


@router.get("/search", response_model=SearchResponse)
async def search_knowledge(q: str = Query(..., min_length=1)):
    service = get_knowledge_service()
    results = service.search(q)
    return SearchResponse(query=q, results=results, total=len(results))


@router.get("/quotes")
async def get_quotes(topic: str | None = None):
    service = get_knowledge_service()
    quotes = service.get_quotes(topic)
    return {"quotes": quotes, "total": len(quotes)}


@router.get("/cases")
async def get_cases(author: str | None = None):
    service = get_knowledge_service()
    cases = service.get_cases(author)
    return {"cases": [c.model_dump() for c in cases], "total": len(cases)}


@router.get("/timeline")
async def get_timeline():
    service = get_knowledge_service()
    entries = service.get_timeline()
    return {"entries": entries}


@router.get("/mental-models")
async def get_mental_models():
    service = get_knowledge_service()
    models = service.get_mental_models()
    return {"models": models, "total": len(models)}


@router.get("/mental-models/{model_id}")
async def get_mental_model_detail(model_id: str):
    service = get_knowledge_service()
    models = service.get_mental_models()
    model = next((m for m in models if m.get("id") == model_id), None)
    if not model:
        raise HTTPException(status_code=404, detail="Mental model not found")
    return model
