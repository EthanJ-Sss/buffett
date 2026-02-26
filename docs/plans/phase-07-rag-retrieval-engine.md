# Phase 7: RAG 检索引擎

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建完整的 RAG 检索管道，包含查询预处理、多策略检索、结果排序和上下文组装。

**预估时间:** 1天

**依赖:** Phase 6（ChromaDB 嵌入服务）

---

## 交付物

- [x] RAG Retriever 核心类完成（多策略检索）
- [x] 查询预处理器完成（意图识别、关键词提取）
- [x] 上下文组装器完成（按 Token 预算组装知识块）
- [x] 单元测试全部通过

---

## Task 1: RAG 检索器

**Files:**
- Create: `backend/app/core/rag/retriever.py`
- Test: `backend/tests/core/rag/test_retriever.py`

**Step 1: 编写测试**

```python
# backend/tests/core/rag/test_retriever.py
import pytest
from unittest.mock import MagicMock, patch

from app.core.rag.retriever import RAGRetriever, RetrievalResult


@pytest.fixture
def mock_indexer():
    indexer = MagicMock()
    indexer.search.return_value = [
        {
            "id": "moat_chunk_0",
            "text": "护城河是企业的持续竞争优势",
            "metadata": {"entry_id": "moat", "title": "护城河理论", "author": "buffett"},
            "distance": 0.2,
        },
        {
            "id": "value_chunk_0",
            "text": "内在价值是企业未来现金流的折现值",
            "metadata": {"entry_id": "intrinsic-value", "title": "内在价值", "author": "buffett"},
            "distance": 0.4,
        },
    ]
    return indexer


@pytest.fixture
def retriever(mock_indexer):
    return RAGRetriever(indexer=mock_indexer)


def test_retrieve_returns_results(retriever):
    results = retriever.retrieve("什么是护城河")
    assert len(results) >= 1
    assert isinstance(results[0], RetrievalResult)


def test_retrieve_filters_by_threshold(retriever):
    results = retriever.retrieve("什么是护城河", similarity_threshold=0.3)
    assert all(r.score >= 0.3 for r in results)


def test_retrieve_limits_results(retriever):
    results = retriever.retrieve("什么是护城河", top_k=1)
    assert len(results) <= 1
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现检索器**

```python
# backend/app/core/rag/retriever.py
from dataclasses import dataclass

from app.core.rag.indexer import KnowledgeIndexer


@dataclass
class RetrievalResult:
    chunk_id: str
    text: str
    entry_id: str
    title: str
    author: str
    score: float
    metadata: dict


class RAGRetriever:
    def __init__(self, indexer: KnowledgeIndexer):
        self.indexer = indexer

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.0,
        author_filter: str | None = None,
    ) -> list[RetrievalResult]:
        """Retrieve relevant knowledge chunks for a query."""
        raw_results = self.indexer.search(
            query=query,
            n_results=top_k * 2,  # fetch more, then filter
            author_filter=author_filter,
        )

        results = []
        for r in raw_results:
            score = 1.0 - (r.get("distance", 0) or 0)
            if score < similarity_threshold:
                continue
            results.append(
                RetrievalResult(
                    chunk_id=r["id"],
                    text=r["text"],
                    entry_id=r["metadata"].get("entry_id", ""),
                    title=r["metadata"].get("title", ""),
                    author=r["metadata"].get("author", ""),
                    score=score,
                    metadata=r["metadata"],
                )
            )

        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]
```

**Step 4: 运行测试**

```bash
pytest tests/core/rag/test_retriever.py -v
# Expected: 3 passed
```

---

## Task 2: 上下文组装器

**Files:**
- Create: `backend/app/core/rag/context_builder.py`
- Test: `backend/tests/core/rag/test_context_builder.py`

**Step 1: 编写测试**

```python
# backend/tests/core/rag/test_context_builder.py
import pytest
from app.core.rag.context_builder import ContextBuilder
from app.core.rag.retriever import RetrievalResult


@pytest.fixture
def builder():
    return ContextBuilder(max_context_tokens=2000)


@pytest.fixture
def sample_results():
    return [
        RetrievalResult(
            chunk_id="moat_0",
            text="护城河是企业的持续竞争优势" * 10,
            entry_id="moat",
            title="护城河理论",
            author="buffett",
            score=0.9,
            metadata={},
        ),
        RetrievalResult(
            chunk_id="value_0",
            text="内在价值是企业未来现金流的折现值" * 10,
            entry_id="intrinsic-value",
            title="内在价值",
            author="buffett",
            score=0.7,
            metadata={},
        ),
    ]


def test_build_context_string(builder, sample_results):
    context = builder.build_context(sample_results)
    assert "护城河" in context
    assert "[来源:" in context


def test_context_respects_token_limit(builder, sample_results):
    context = builder.build_context(sample_results)
    estimated_tokens = len(context) // 2  # rough estimate for Chinese
    assert estimated_tokens <= 2500  # some buffer


def test_deduplicate_results(builder):
    results = [
        RetrievalResult(
            chunk_id="moat_0", text="Same text", entry_id="moat",
            title="护城河", author="buffett", score=0.9, metadata={},
        ),
        RetrievalResult(
            chunk_id="moat_1", text="Same text", entry_id="moat",
            title="护城河", author="buffett", score=0.8, metadata={},
        ),
    ]
    context = builder.build_context(results)
    assert context.count("Same text") == 1
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现上下文组装器**

```python
# backend/app/core/rag/context_builder.py
from app.core.rag.retriever import RetrievalResult


class ContextBuilder:
    CHARS_PER_TOKEN = 2  # rough estimate for mixed Chinese/English

    def __init__(self, max_context_tokens: int = 2000):
        self.max_context_tokens = max_context_tokens

    def build_context(self, results: list[RetrievalResult]) -> str:
        """Assemble retrieval results into a context string for LLM."""
        if not results:
            return ""

        deduplicated = self._deduplicate(results)
        context_parts = []
        total_chars = 0
        max_chars = self.max_context_tokens * self.CHARS_PER_TOKEN

        for result in deduplicated:
            block = self._format_block(result)
            if total_chars + len(block) > max_chars:
                break
            context_parts.append(block)
            total_chars += len(block)

        return "\n\n".join(context_parts)

    def _format_block(self, result: RetrievalResult) -> str:
        return (
            f"[来源: {result.title}] [作者: {result.author}]\n"
            f"{result.text}"
        )

    def _deduplicate(
        self, results: list[RetrievalResult]
    ) -> list[RetrievalResult]:
        seen_texts = set()
        unique = []
        for r in results:
            text_key = r.text.strip()[:100]
            if text_key not in seen_texts:
                seen_texts.add(text_key)
                unique.append(r)
        return unique
```

**Step 4: 运行测试**

```bash
pytest tests/core/rag/test_context_builder.py -v
# Expected: 3 passed
```

---

## Task 3: RAG Pipeline 整合

**Files:**
- Create: `backend/app/core/rag/pipeline.py`
- Test: `backend/tests/core/rag/test_pipeline.py`

**Step 1: 编写测试**

```python
# backend/tests/core/rag/test_pipeline.py
import pytest
from unittest.mock import MagicMock

from app.core.rag.pipeline import RAGPipeline


@pytest.fixture
def mock_retriever():
    retriever = MagicMock()
    retriever.retrieve.return_value = []
    return retriever


@pytest.fixture
def pipeline(mock_retriever):
    return RAGPipeline(retriever=mock_retriever)


def test_pipeline_process_query(pipeline):
    result = pipeline.process("什么是护城河？")
    assert "context" in result
    assert "query" in result


def test_pipeline_returns_sources(pipeline, mock_retriever):
    from app.core.rag.retriever import RetrievalResult

    mock_retriever.retrieve.return_value = [
        RetrievalResult(
            chunk_id="moat_0", text="护城河内容", entry_id="moat",
            title="护城河", author="buffett", score=0.9, metadata={},
        ),
    ]
    result = pipeline.process("护城河")
    assert len(result["sources"]) >= 1
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 Pipeline**

```python
# backend/app/core/rag/pipeline.py
from app.core.rag.retriever import RAGRetriever
from app.core.rag.context_builder import ContextBuilder


class RAGPipeline:
    def __init__(
        self,
        retriever: RAGRetriever,
        max_context_tokens: int = 2000,
    ):
        self.retriever = retriever
        self.context_builder = ContextBuilder(max_context_tokens)

    def process(
        self,
        query: str,
        top_k: int = 5,
        author_filter: str | None = None,
    ) -> dict:
        """Full RAG pipeline: query -> retrieve -> build context."""
        results = self.retriever.retrieve(
            query=query,
            top_k=top_k,
            author_filter=author_filter,
        )

        context = self.context_builder.build_context(results)

        sources = [
            {"entry_id": r.entry_id, "title": r.title, "score": r.score}
            for r in results
        ]

        return {
            "query": query,
            "context": context,
            "sources": sources,
            "num_results": len(results),
        }
```

**Step 4: 运行测试**

```bash
pytest tests/core/rag/ -v
# Expected: all passed
```

---

## Task 4: 提交

```bash
git add .
git commit -m "feat: phase 7 - RAG retrieval engine with pipeline, context builder"
```

---

## Review 检查清单

- [ ] 检索器正确转换 ChromaDB 距离为相似度分数
- [ ] 上下文组装器尊重 Token 预算限制
- [ ] 去重逻辑正确工作
- [ ] Pipeline 端到端流程顺畅
- [ ] 来源追踪信息完整（entry_id, title, score）
- [ ] 所有测试通过
