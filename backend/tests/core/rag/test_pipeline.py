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
