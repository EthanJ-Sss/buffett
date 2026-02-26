# Phase 10: 知识库后端 API

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现设计文档中定义的全部知识库 API 端点，提供主题浏览、搜索、语录、案例、时间线和思维模型接口。

**预估时间:** 1天

**依赖:** Phase 2（知识库结构）, Phase 6（ChromaDB）

---

## 交付物

- [x] 知识库 API 全部 8 个端点实现完成
- [x] `KnowledgeService` 业务逻辑层完成
- [x] API 响应模型（Pydantic）定义完成
- [x] 集成测试通过

---

## Task 1: API 响应模型

**Files:**
- Create: `backend/app/models/api_responses.py`

**Step 1: 定义响应模型**

```python
# backend/app/models/api_responses.py
from pydantic import BaseModel
from app.models.knowledge import (
    KnowledgeEntry,
    TopicTreeNode,
    Quote,
    CaseStudy,
)


class TopicTreeResponse(BaseModel):
    tree: list[TopicTreeNode]


class TopicDetailResponse(BaseModel):
    entry: KnowledgeEntry
    content: str
    related_entries: list[KnowledgeEntry] = []
    quotes: list[Quote] = []


class SearchResultItem(BaseModel):
    entry_id: str
    title: str
    summary: str
    score: float
    author: str


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
    total: int


class QuoteListResponse(BaseModel):
    quotes: list[Quote]
    total: int


class CaseListResponse(BaseModel):
    cases: list[CaseStudy]
    total: int


class CaseDetailResponse(BaseModel):
    case: CaseStudy
    content: str


class TimelineEntry(BaseModel):
    year: int
    decade: str
    key_themes: list[str]
    key_quotes: list[str]
    file: str


class TimelineResponse(BaseModel):
    entries: list[TimelineEntry]


class MentalModelSummary(BaseModel):
    id: str
    name: str
    discipline: str
    tags: list[str] = []


class MentalModelListResponse(BaseModel):
    models: list[MentalModelSummary]
    total: int


class MentalModelDetailResponse(BaseModel):
    id: str
    name: str
    discipline: str
    content: str
    related_models: list[str] = []
```

---

## Task 2: KnowledgeService 业务逻辑

**Files:**
- Create: `backend/app/services/knowledge_service.py`
- Test: `backend/tests/services/test_knowledge_service.py`

**Step 1: 编写测试**

```python
# backend/tests/services/test_knowledge_service.py
import pytest
from unittest.mock import MagicMock
from app.services.knowledge_service import KnowledgeService


@pytest.fixture
def mock_loader():
    loader = MagicMock()
    loader.build_topic_tree.return_value = []
    loader.load_all_entries.return_value = []
    return loader


@pytest.fixture
def mock_indexer():
    indexer = MagicMock()
    indexer.search.return_value = []
    return indexer


@pytest.fixture
def service(mock_loader, mock_indexer):
    return KnowledgeService(loader=mock_loader, indexer=mock_indexer)


def test_get_topic_tree(service):
    tree = service.get_topic_tree()
    assert isinstance(tree, list)


def test_search(service, mock_indexer):
    mock_indexer.search.return_value = [
        {
            "id": "moat_0",
            "text": "护城河内容",
            "metadata": {"entry_id": "moat", "title": "护城河", "author": "buffett"},
            "distance": 0.2,
        }
    ]
    results = service.search("护城河")
    assert len(results) >= 1
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 KnowledgeService**

```python
# backend/app/services/knowledge_service.py
from app.services.knowledge_loader import KnowledgeLoader
from app.core.rag.indexer import KnowledgeIndexer
from app.models.knowledge import TopicTreeNode, KnowledgeEntry, Quote
from app.models.api_responses import SearchResultItem


class KnowledgeService:
    def __init__(self, loader: KnowledgeLoader, indexer: KnowledgeIndexer):
        self.loader = loader
        self.indexer = indexer

    def get_topic_tree(self) -> list[TopicTreeNode]:
        return self.loader.build_topic_tree()

    def get_topic_detail(self, topic_id: str) -> dict:
        entries = self.loader.load_all_entries()
        entry = next((e for e in entries if e.id == topic_id), None)
        if not entry:
            return None

        content = ""
        file_path = self.loader.base_path / entry.content_path
        if file_path.exists():
            raw = file_path.read_text(encoding="utf-8")
            _, content = self.loader.parse_frontmatter(raw)

        related = [e for e in entries if e.id in entry.related]

        return {
            "entry": entry,
            "content": content,
            "related_entries": related,
        }

    def search(self, query: str, limit: int = 10) -> list[SearchResultItem]:
        raw_results = self.indexer.search(query, n_results=limit)
        results = []
        seen_entries = set()

        for r in raw_results:
            entry_id = r["metadata"].get("entry_id", "")
            if entry_id in seen_entries:
                continue
            seen_entries.add(entry_id)
            results.append(
                SearchResultItem(
                    entry_id=entry_id,
                    title=r["metadata"].get("title", ""),
                    summary=r["text"][:200],
                    score=1.0 - (r.get("distance", 0) or 0),
                    author=r["metadata"].get("author", ""),
                )
            )

        return results

    def get_quotes(self, topic: str | None = None) -> list[dict]:
        try:
            data = self.loader.load_json("shared/quotes/by-topic.json")
            all_quotes = []
            for topic_key, topic_data in data.get("topics", {}).items():
                if topic and topic != topic_key:
                    continue
                all_quotes.extend(topic_data.get("quotes", []))
            return all_quotes
        except Exception:
            return []

    def get_cases(self, author: str | None = None) -> list[dict]:
        entries = self.loader.load_all_entries()
        cases = [
            e for e in entries
            if e.category.value == "case_study"
            and (not author or e.author.value == author)
        ]
        return cases

    def get_timeline(self) -> list[dict]:
        try:
            data = self.loader.load_json("buffett/letters/index.json")
            return data.get("letters", [])
        except Exception:
            return []

    def get_mental_models(self) -> list[dict]:
        try:
            data = self.loader.load_json("munger/mental-models/index.json")
            return data.get("mental_models", [])
        except Exception:
            return []
```

**Step 4: 运行测试**

```bash
pytest tests/services/test_knowledge_service.py -v
# Expected: 2 passed
```

---

## Task 3: API 路由

**Files:**
- Create: `backend/app/api/routes/knowledge.py`
- Test: `backend/tests/api/test_knowledge_api.py`

**Step 1: 编写测试**

```python
# backend/tests/api/test_knowledge_api.py
import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_get_topics(client):
    response = await client.get("/api/knowledge/topics")
    assert response.status_code == 200
    data = response.json()
    assert "tree" in data


@pytest.mark.asyncio
async def test_search(client):
    response = await client.get("/api/knowledge/search?q=护城河")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "query" in data
```

**Step 2: 实现 API 路由**

```python
# backend/app/api/routes/knowledge.py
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
```

**Step 3: 在 `main.py` 中注册路由**

```python
from app.api.routes.knowledge import router as knowledge_router
app.include_router(knowledge_router)
```

**Step 4: 运行测试**

```bash
pytest tests/api/test_knowledge_api.py -v
# Expected: 2 passed
```

---

## Task 4: 提交

```bash
git add .
git commit -m "feat: phase 10 - knowledge API endpoints (topics, search, quotes, cases, timeline, mental models)"
```

---

## Review 检查清单

- [ ] 8 个 API 端点全部实现
- [ ] 端点路径与设计文档 API 设计一致
- [ ] 搜索端点返回相关性排序结果
- [ ] 404 处理正确
- [ ] API 响应模型与 TypeScript 类型定义对应
- [ ] 所有测试通过
