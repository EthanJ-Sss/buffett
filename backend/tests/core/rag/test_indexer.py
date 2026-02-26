import pytest
import tempfile
from pathlib import Path

from app.core.rag.indexer import KnowledgeIndexer


@pytest.fixture
def sample_knowledge_dir(tmp_path):
    philosophy_dir = tmp_path / "buffett" / "philosophy"
    philosophy_dir.mkdir(parents=True)

    (philosophy_dir / "moat.md").write_text(
        """---
title: "护城河"
category: "investment_philosophy"
author: "buffett"
tags: ["moat"]
summary: "护城河理论"
---

# 护城河理论

护城河是企业的持续竞争优势。巴菲特寻找拥有宽广护城河的企业。
""",
        encoding="utf-8",
    )
    return tmp_path


@pytest.fixture
def indexer(sample_knowledge_dir, tmp_path):
    # Mock embedding function for testing
    class MockEmbeddingFunction:
        def __call__(self, input: list[str]) -> list[list[float]]:
            return [[0.1] * 10 for _ in input]

    indexer = KnowledgeIndexer(
        knowledge_path=str(sample_knowledge_dir),
        chroma_path=str(tmp_path / "chroma"),
    )
    # Inject mock embedding function
    indexer.embedding_function = MockEmbeddingFunction()
    return indexer


def test_build_index(indexer):
    stats = indexer.build_index()
    assert stats["documents_indexed"] >= 1
    assert stats["chunks_created"] >= 1


def test_search_after_index(indexer):
    indexer.build_index()
    results = indexer.search("护城河是什么")
    assert len(results) >= 1
