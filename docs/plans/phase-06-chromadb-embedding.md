# Phase 6: ChromaDB 向量数据库与嵌入服务

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 集成 ChromaDB 向量数据库，构建知识库文档的嵌入索引，支持语义检索。

**预估时间:** 1天

**依赖:** Phase 1（项目脚手架）, Phase 2（知识库结构）

**可并行:** 与 Phase 8（LLM 客户端）同时进行

---

## 交付物

- [x] ChromaDB 客户端封装完成
- [x] 文档嵌入服务完成（支持 Markdown 文档分块和向量化）
- [x] 知识库索引构建脚本完成
- [x] 语义搜索接口完成
- [x] 单元测试全部通过

---

## Task 1: ChromaDB 客户端封装

**Files:**
- Create: `backend/app/core/rag/chroma_client.py`
- Test: `backend/tests/core/rag/test_chroma_client.py`

**Step 1: 编写测试**

```python
# backend/tests/core/rag/test_chroma_client.py
import pytest
import tempfile
from app.core.rag.chroma_client import ChromaManager


@pytest.fixture
def chroma_manager(tmp_path):
    return ChromaManager(persist_directory=str(tmp_path / "chroma"))


def test_get_or_create_collection(chroma_manager):
    collection = chroma_manager.get_or_create_collection("test_collection")
    assert collection is not None
    assert collection.name == "test_collection"


def test_add_documents(chroma_manager):
    collection = chroma_manager.get_or_create_collection("test_docs")
    chroma_manager.add_documents(
        collection_name="test_docs",
        documents=["This is a test document about investing"],
        metadatas=[{"source": "test", "author": "buffett"}],
        ids=["doc_1"],
    )
    assert collection.count() == 1


def test_query_documents(chroma_manager):
    collection = chroma_manager.get_or_create_collection("test_query")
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
```

**Step 2: 运行测试，确认失败**

```bash
cd backend
pytest tests/core/rag/test_chroma_client.py -v
# Expected: FAIL - ModuleNotFoundError
```

**Step 3: 实现 ChromaDB 客户端**

```python
# backend/app/core/rag/chroma_client.py
import chromadb
from chromadb.config import Settings as ChromaSettings


class ChromaManager:
    def __init__(self, persist_directory: str = "./data/chromadb"):
        self.client = chromadb.Client(
            ChromaSettings(
                persist_directory=persist_directory,
                anonymized_telemetry=False,
            )
        )
        self._collections: dict[str, chromadb.Collection] = {}

    def get_or_create_collection(
        self, name: str, embedding_function=None
    ) -> chromadb.Collection:
        collection = self.client.get_or_create_collection(
            name=name,
            embedding_function=embedding_function,
        )
        self._collections[name] = collection
        return collection

    def add_documents(
        self,
        collection_name: str,
        documents: list[str],
        metadatas: list[dict] | None = None,
        ids: list[str] | None = None,
    ):
        collection = self._get_collection(collection_name)
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
        )

    def query(
        self,
        collection_name: str,
        query_texts: list[str],
        n_results: int = 5,
        where: dict | None = None,
    ) -> dict:
        collection = self._get_collection(collection_name)
        kwargs = {
            "query_texts": query_texts,
            "n_results": n_results,
        }
        if where:
            kwargs["where"] = where
        return collection.query(**kwargs)

    def delete_collection(self, name: str):
        self.client.delete_collection(name)
        self._collections.pop(name, None)

    def _get_collection(self, name: str) -> chromadb.Collection:
        if name not in self._collections:
            self._collections[name] = self.client.get_collection(name)
        return self._collections[name]
```

**Step 4: 运行测试，确认通过**

```bash
pytest tests/core/rag/test_chroma_client.py -v
# Expected: 3 passed
```

---

## Task 2: 文档分块器 (Chunker)

**Files:**
- Create: `backend/app/core/rag/chunker.py`
- Test: `backend/tests/core/rag/test_chunker.py`

**Step 1: 编写测试**

```python
# backend/tests/core/rag/test_chunker.py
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现分块器**

```python
# backend/app/core/rag/chunker.py
import re
from dataclasses import dataclass, field


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)
    chunk_index: int = 0


class MarkdownChunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(
        self, text: str, metadata: dict | None = None
    ) -> list[Chunk]:
        """Split plain text into overlapping chunks."""
        if metadata is None:
            metadata = {}

        words = text.split()
        chunks = []
        start = 0

        while start < len(words):
            end = start + self.chunk_size // 4  # approximate words per chunk
            chunk_text = " ".join(words[start:end])

            if len(chunk_text) > self.chunk_size:
                chunk_text = chunk_text[: self.chunk_size]

            chunks.append(
                Chunk(
                    text=chunk_text.strip(),
                    metadata={**metadata},
                    chunk_index=len(chunks),
                )
            )

            overlap_words = self.chunk_overlap // 4
            start = end - overlap_words if end - overlap_words > start else end

        return chunks if chunks else [Chunk(text=text.strip(), metadata=metadata)]

    def chunk_markdown(
        self, text: str, metadata: dict | None = None
    ) -> list[Chunk]:
        """Split markdown by headers, then by size if needed."""
        if metadata is None:
            metadata = {}

        body = self._strip_frontmatter(text)
        sections = self._split_by_headers(body)
        chunks = []

        for section_title, section_text in sections:
            section_meta = {**metadata, "section": section_title}
            if len(section_text) <= self.chunk_size:
                chunks.append(
                    Chunk(
                        text=section_text.strip(),
                        metadata=section_meta,
                        chunk_index=len(chunks),
                    )
                )
            else:
                sub_chunks = self.chunk_text(section_text, section_meta)
                for sc in sub_chunks:
                    sc.chunk_index = len(chunks)
                    chunks.append(sc)

        return chunks if chunks else [Chunk(text=body.strip(), metadata=metadata)]

    def _strip_frontmatter(self, text: str) -> str:
        pattern = r"^---\s*\n.*?\n---\s*\n"
        return re.sub(pattern, "", text, flags=re.DOTALL).strip()

    def _split_by_headers(self, text: str) -> list[tuple[str, str]]:
        pattern = r"(^#{1,3}\s+.+)$"
        parts = re.split(pattern, text, flags=re.MULTILINE)
        sections = []
        current_title = "Introduction"
        current_text = ""

        for part in parts:
            if re.match(r"^#{1,3}\s+", part):
                if current_text.strip():
                    sections.append((current_title, current_text.strip()))
                current_title = part.strip("# \n")
                current_text = ""
            else:
                current_text += part

        if current_text.strip():
            sections.append((current_title, current_text.strip()))

        return sections
```

**Step 4: 运行测试**

```bash
pytest tests/core/rag/test_chunker.py -v
# Expected: 4 passed
```

---

## Task 3: 嵌入索引构建服务

**Files:**
- Create: `backend/app/core/rag/indexer.py`
- Test: `backend/tests/core/rag/test_indexer.py`

**Step 1: 编写测试**

```python
# backend/tests/core/rag/test_indexer.py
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
    return KnowledgeIndexer(
        knowledge_path=str(sample_knowledge_dir),
        chroma_path=str(tmp_path / "chroma"),
    )


def test_build_index(indexer):
    stats = indexer.build_index()
    assert stats["documents_indexed"] >= 1
    assert stats["chunks_created"] >= 1


def test_search_after_index(indexer):
    indexer.build_index()
    results = indexer.search("护城河是什么")
    assert len(results) >= 1
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现索引构建器**

```python
# backend/app/core/rag/indexer.py
from pathlib import Path

from app.core.rag.chroma_client import ChromaManager
from app.core.rag.chunker import MarkdownChunker
from app.services.knowledge_loader import KnowledgeLoader


COLLECTION_NAME = "knowledge_base"


class KnowledgeIndexer:
    def __init__(
        self,
        knowledge_path: str,
        chroma_path: str = "./data/chromadb",
        chunk_size: int = 500,
    ):
        self.loader = KnowledgeLoader(knowledge_path)
        self.chroma = ChromaManager(persist_directory=chroma_path)
        self.chunker = MarkdownChunker(chunk_size=chunk_size)
        self.collection_name = COLLECTION_NAME

    def build_index(self) -> dict:
        """Build vector index from all knowledge base documents."""
        self.chroma.get_or_create_collection(self.collection_name)

        entries = self.loader.load_all_entries()
        total_chunks = 0

        for entry in entries:
            file_path = self.loader.base_path / entry.content_path
            if not file_path.exists():
                continue

            content = file_path.read_text(encoding="utf-8")
            chunks = self.chunker.chunk_markdown(
                content,
                metadata={
                    "entry_id": entry.id,
                    "title": entry.title,
                    "author": entry.author.value,
                    "category": entry.category.value,
                    "tags": ",".join(entry.tags),
                },
            )

            if not chunks:
                continue

            self.chroma.add_documents(
                collection_name=self.collection_name,
                documents=[c.text for c in chunks],
                metadatas=[c.metadata for c in chunks],
                ids=[f"{entry.id}_chunk_{i}" for i in range(len(chunks))],
            )
            total_chunks += len(chunks)

        return {
            "documents_indexed": len(entries),
            "chunks_created": total_chunks,
        }

    def search(
        self,
        query: str,
        n_results: int = 5,
        author_filter: str | None = None,
    ) -> list[dict]:
        """Search the knowledge base using semantic similarity."""
        where = {"author": author_filter} if author_filter else None

        results = self.chroma.query(
            collection_name=self.collection_name,
            query_texts=[query],
            n_results=n_results,
            where=where,
        )

        search_results = []
        for i, doc_id in enumerate(results["ids"][0]):
            search_results.append({
                "id": doc_id,
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i] if results.get("distances") else None,
            })

        return search_results
```

**Step 4: 运行测试**

```bash
pytest tests/core/rag/test_indexer.py -v
# Expected: 2 passed
```

---

## Task 4: 创建索引构建 CLI 脚本

**Files:**
- Create: `backend/scripts/build_index.py`

```python
# backend/scripts/build_index.py
"""CLI script to build the ChromaDB knowledge base index."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.rag.indexer import KnowledgeIndexer
from app.config import settings


def main():
    print("Building knowledge base index...")
    indexer = KnowledgeIndexer(
        knowledge_path=settings.knowledge_base_path,
        chroma_path=settings.chromadb_path,
    )
    stats = indexer.build_index()
    print(f"Done! Indexed {stats['documents_indexed']} documents, "
          f"created {stats['chunks_created']} chunks.")


if __name__ == "__main__":
    main()
```

**Step 5: 验证脚本**

```bash
cd backend
python scripts/build_index.py
# Expected: 输出索引统计信息
```

---

## Task 5: 提交

```bash
git add .
git commit -m "feat: phase 6 - ChromaDB integration with document chunking and embedding index"
```

---

## Review 检查清单

- [ ] ChromaDB 客户端 CRUD 操作正常
- [ ] Markdown 分块器正确处理 frontmatter
- [ ] 分块器按标题分段，大段内容按大小继续分块
- [ ] 索引构建器能遍历所有知识库文档
- [ ] 语义搜索返回相关结果
- [ ] CLI 脚本可独立运行
- [ ] 所有测试通过
