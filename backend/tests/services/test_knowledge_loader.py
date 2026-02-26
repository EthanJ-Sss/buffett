import pytest
from pathlib import Path

from app.services.knowledge_loader import KnowledgeLoader


@pytest.fixture
def sample_knowledge_dir(tmp_path):
    """Create a minimal knowledge directory for testing."""
    philosophy_dir = tmp_path / "buffett" / "philosophy"
    philosophy_dir.mkdir(parents=True)

    md_file = philosophy_dir / "moat-theory.md"
    md_file.write_text(
        """---
title: "护城河理论"
category: "investment_philosophy"
author: "buffett"
sources: ["letters/1995"]
related: ["intrinsic-value"]
tags: ["moat", "competitive-advantage"]
summary: "企业的护城河是保护其长期盈利能力的持续竞争优势"
---

# 护城河理论

护城河（Economic Moat）是巴菲特最重要的投资概念之一...
""",
        encoding="utf-8",
    )
    return tmp_path


def test_parse_frontmatter(sample_knowledge_dir):
    loader = KnowledgeLoader(str(sample_knowledge_dir))
    entry = loader.parse_markdown_entry(
        str(sample_knowledge_dir / "buffett" / "philosophy" / "moat-theory.md")
    )
    assert entry.title == "护城河理论"
    assert entry.author.value == "buffett"
    assert "moat" in entry.tags


def test_load_all_entries(sample_knowledge_dir):
    loader = KnowledgeLoader(str(sample_knowledge_dir))
    entries = loader.load_all_entries()
    assert len(entries) >= 1


def test_build_topic_tree(sample_knowledge_dir):
    loader = KnowledgeLoader(str(sample_knowledge_dir))
    tree = loader.build_topic_tree()
    assert len(tree) > 0
