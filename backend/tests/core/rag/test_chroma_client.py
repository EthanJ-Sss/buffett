import pytest
import tempfile
from app.core.rag.chroma_client import ChromaManager


@pytest.fixture
def chroma_manager(tmp_path):
    return ChromaManager(persist_directory=str(tmp_path / "chroma"))


class MockEmbeddingFunction:
    def __call__(self, input: list[str]) -> list[list[float]]:
        return [[0.1] * 10 for _ in input]


def test_get_or_create_collection(chroma_manager):
    collection = chroma_manager.get_or_create_collection("test_collection", embedding_function=MockEmbeddingFunction())
    assert collection is not None
    assert collection.name == "test_collection"


def test_add_documents(chroma_manager):
    collection = chroma_manager.get_or_create_collection("test_docs", embedding_function=MockEmbeddingFunction())
    chroma_manager.add_documents(
        collection_name="test_docs",
        documents=["This is a test document about investing"],
        metadatas=[{"source": "test", "author": "buffett"}],
        ids=["doc_1"],
    )
    assert collection.count() == 1


def test_query_documents(chroma_manager):
    collection = chroma_manager.get_or_create_collection("test_query", embedding_function=MockEmbeddingFunction())
    chroma_manager.add_documents(
        collection_name="test_query",
        documents=[
            "Warren Buffett believes in value investing",
            "Charlie Munger uses mental models from multiple disciplines",
            "The weather today is sunny",
        ],
        metadatas=[
            {"author": "buffett", "topic": "philosophy"},
            {"author": "munger", "topic": "mental-models"},
            {"author": "other", "topic": "weather"},
        ],
        ids=["doc_1", "doc_2", "doc_3"],
    )
    results = chroma_manager.query(
        collection_name="test_query",
        query_texts=["value investing principles"],
        n_results=2,
    )
    assert len(results["ids"][0]) == 2
    assert "doc_1" in results["ids"][0]
