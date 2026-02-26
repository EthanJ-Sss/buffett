import pytest
from app.core.rag.chunker import MarkdownChunker


@pytest.fixture
def chunker():
    return MarkdownChunker(chunk_size=500, chunk_overlap=50)


def test_chunk_simple_text(chunker):
    text = "This is a short document. " * 50
    chunks = chunker.chunk_text(text)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk.text) <= 600  # chunk_size + some tolerance


def test_chunk_by_headers(chunker):
    text = """# Section 1
Content of section 1.

## Subsection 1.1
More content here.

# Section 2
Content of section 2.
"""
    chunks = chunker.chunk_markdown(text)
    assert len(chunks) >= 2


def test_chunk_preserves_metadata(chunker):
    text = "Short document about investing."
    chunks = chunker.chunk_text(text, metadata={"source": "test"})
    assert chunks[0].metadata["source"] == "test"


def test_chunk_with_frontmatter(chunker):
    text = """---
title: "Test"
author: "buffett"
---

# Main Content
This is the main content.
"""
    chunks = chunker.chunk_markdown(text)
    assert all("---" not in c.text for c in chunks)
