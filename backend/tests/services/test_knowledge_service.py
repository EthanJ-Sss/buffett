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
