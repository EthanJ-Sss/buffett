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
