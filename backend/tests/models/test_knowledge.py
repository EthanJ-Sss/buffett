import pytest
from app.models.knowledge import (
    KnowledgeEntry,
    KnowledgeCategory,
    KnowledgeAuthor,
    TopicTreeNode,
)


def test_knowledge_entry_valid():
    entry = KnowledgeEntry(
        id="moat-theory",
        title="护城河理论",
        category=KnowledgeCategory.INVESTMENT_PHILOSOPHY,
        author=KnowledgeAuthor.BUFFETT,
        sources=["letters/1995", "books/the-warren-buffett-way/ch5"],
        related=["intrinsic-value", "competitive-advantage"],
        tags=["moat", "competitive-advantage", "durable"],
        summary="企业的护城河是保护其长期盈利能力的持续竞争优势",
        content_path="buffett/philosophy/moat-theory.md",
    )
    assert entry.id == "moat-theory"
    assert entry.author == KnowledgeAuthor.BUFFETT


def test_knowledge_entry_missing_required_field():
    with pytest.raises(Exception):
        KnowledgeEntry(title="test")


def test_topic_tree_node():
    node = TopicTreeNode(
        id="buffett",
        label="巴菲特",
        children=[
            TopicTreeNode(id="buffett-philosophy", label="投资哲学", children=[]),
        ],
    )
    assert len(node.children) == 1
