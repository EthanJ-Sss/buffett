# Phase 2: 知识库文件结构与元数据标准

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 建立知识库的完整目录结构、元数据标准和索引机制，为后续内容填充和向量检索奠定基础。

**预估时间:** 0.5天

**依赖:** Phase 1（项目脚手架）

---

## 交付物

- [x] 知识库完整目录结构已创建
- [x] 元数据 Schema 定义完成（Pydantic 模型）
- [x] 知识库索引文件 `index.json` 结构定义完成
- [x] 知识库加载与解析工具类完成
- [x] 单元测试通过

---

## Task 1: 创建知识库目录结构

**Files:**
- Create: `backend/knowledge/` 下的完整目录树

**Step 1: 创建所有目录**

```bash
cd backend
mkdir -p knowledge/sources
mkdir -p knowledge/buffett/philosophy
mkdir -p knowledge/buffett/letters/{1960s,1970s,1980s,1990s,2000s,2010s,2020s}
mkdir -p knowledge/buffett/interviews/{annual-meetings,university-talks,media-interviews}
mkdir -p knowledge/buffett/cases/{successes,failures}
mkdir -p knowledge/munger/philosophy
mkdir -p knowledge/munger/mental-models/{mathematics,psychology,economics,biology,physics,engineering}
mkdir -p knowledge/munger/speeches
mkdir -p knowledge/munger/cases
mkdir -p knowledge/shared/frameworks
mkdir -p knowledge/shared/quotes
mkdir -p knowledge/prompts/personas
mkdir -p knowledge/prompts/tasks
mkdir -p knowledge/prompts/rag
```

---

## Task 2: 定义知识库 Pydantic 数据模型

**Files:**
- Create: `backend/app/models/knowledge.py`
- Test: `backend/tests/models/test_knowledge.py`

**Step 1: 编写测试**

```python
# backend/tests/models/test_knowledge.py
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
```

**Step 2: 运行测试，确认失败**

```bash
cd backend
pytest tests/models/test_knowledge.py -v
# Expected: FAIL - ModuleNotFoundError
```

**Step 3: 实现数据模型**

```python
# backend/app/models/knowledge.py
from enum import Enum

from pydantic import BaseModel


class KnowledgeCategory(str, Enum):
    INVESTMENT_PHILOSOPHY = "investment_philosophy"
    MENTAL_MODEL = "mental_model"
    CASE_STUDY = "case_study"
    LETTER = "letter"
    SPEECH = "speech"
    INTERVIEW = "interview"
    FRAMEWORK = "framework"
    QUOTE = "quote"


class KnowledgeAuthor(str, Enum):
    BUFFETT = "buffett"
    MUNGER = "munger"
    SHARED = "shared"


class KnowledgeEntry(BaseModel):
    id: str
    title: str
    category: KnowledgeCategory
    author: KnowledgeAuthor
    sources: list[str] = []
    related: list[str] = []
    tags: list[str] = []
    summary: str = ""
    content_path: str = ""


class TopicTreeNode(BaseModel):
    id: str
    label: str
    children: list["TopicTreeNode"] = []
    entry_id: str | None = None


class Quote(BaseModel):
    id: str
    text: str
    author: KnowledgeAuthor
    source: str
    year: int | None = None
    topics: list[str] = []


class CaseStudy(BaseModel):
    id: str
    title: str
    company: str
    author: KnowledgeAuthor
    outcome: str  # "success" | "failure"
    year_start: int
    year_end: int | None = None
    summary: str
    content_path: str
    tags: list[str] = []
```

**Step 4: 运行测试，确认通过**

```bash
pytest tests/models/test_knowledge.py -v
# Expected: 3 passed
```

---

## Task 3: 创建知识库索引文件模板

**Files:**
- Create: `backend/knowledge/sources/books.json`
- Create: `backend/knowledge/sources/speeches.json`
- Create: `backend/knowledge/sources/cases.json`
- Create: `backend/knowledge/buffett/letters/index.json`
- Create: `backend/knowledge/munger/mental-models/index.json`
- Create: `backend/knowledge/shared/quotes/by-topic.json`

**Step 1: 创建 `backend/knowledge/sources/books.json`**

```json
{
  "books": [
    {
      "id": "snowball",
      "title": "滚雪球 (The Snowball)",
      "author_name": "Alice Schroeder",
      "subject": "buffett",
      "year": 2008,
      "key_topics": ["biography", "early-life", "investment-evolution"]
    },
    {
      "id": "essays-of-buffett",
      "title": "巴菲特致股东的信 (The Essays of Warren Buffett)",
      "author_name": "Lawrence Cunningham",
      "subject": "buffett",
      "year": 1997,
      "key_topics": ["corporate-governance", "investing", "accounting"]
    },
    {
      "id": "poor-charlies-almanack",
      "title": "穷查理宝典 (Poor Charlie's Almanack)",
      "author_name": "Peter Kaufman",
      "subject": "munger",
      "year": 2005,
      "key_topics": ["mental-models", "worldly-wisdom", "psychology"]
    }
  ]
}
```

**Step 2: 创建 `backend/knowledge/buffett/letters/index.json`**

```json
{
  "letters": [
    {
      "year": 1965,
      "decade": "1960s",
      "file": "1960s/1965.md",
      "key_themes": ["partnership-letters", "value-investing-origins"],
      "key_quotes": []
    }
  ],
  "_template": {
    "year": "int",
    "decade": "string (1960s-2020s)",
    "file": "relative path to markdown file",
    "key_themes": "array of theme tags",
    "key_quotes": "array of notable quotes from this letter"
  }
}
```

**Step 3: 创建 `backend/knowledge/munger/mental-models/index.json`**

```json
{
  "mental_models": [
    {
      "id": "compound-interest",
      "name": "复利效应",
      "discipline": "mathematics",
      "file": "mathematics/compound-interest.md",
      "related_models": ["opportunity-cost", "time-value"],
      "tags": ["math", "fundamental"]
    }
  ],
  "_template": {
    "id": "unique identifier",
    "name": "Chinese name",
    "discipline": "mathematics|psychology|economics|biology|physics|engineering",
    "file": "relative path to detail markdown",
    "related_models": "array of related model ids",
    "tags": "array of tags"
  }
}
```

**Step 4: 创建 `backend/knowledge/shared/quotes/by-topic.json`**

```json
{
  "topics": {
    "value-investing": {
      "quotes": [
        {
          "id": "price-is-what-you-pay",
          "text": "Price is what you pay. Value is what you get.",
          "text_cn": "价格是你所付出的，价值是你所得到的。",
          "author": "buffett",
          "source": "Berkshire Hathaway Annual Letter 2008",
          "year": 2008
        }
      ]
    }
  },
  "_template": {
    "id": "unique quote id",
    "text": "original English quote",
    "text_cn": "Chinese translation",
    "author": "buffett|munger",
    "source": "specific source reference",
    "year": "year of the quote"
  }
}
```

---

## Task 4: 创建知识库加载服务

**Files:**
- Create: `backend/app/services/knowledge_loader.py`
- Test: `backend/tests/services/test_knowledge_loader.py`

**Step 1: 编写测试**

```python
# backend/tests/services/test_knowledge_loader.py
import pytest
import json
import tempfile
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
```

**Step 2: 运行测试，确认失败**

```bash
pytest tests/services/test_knowledge_loader.py -v
# Expected: FAIL
```

**Step 3: 实现知识库加载器**

```python
# backend/app/services/knowledge_loader.py
import json
import re
from pathlib import Path

import yaml

from app.models.knowledge import (
    KnowledgeEntry,
    KnowledgeCategory,
    KnowledgeAuthor,
    TopicTreeNode,
)


class KnowledgeLoader:
    def __init__(self, knowledge_path: str):
        self.base_path = Path(knowledge_path)

    def parse_frontmatter(self, content: str) -> tuple[dict, str]:
        """Extract YAML frontmatter and body from markdown."""
        pattern = r"^---\s*\n(.*?)\n---\s*\n(.*)$"
        match = re.match(pattern, content, re.DOTALL)
        if not match:
            return {}, content
        frontmatter = yaml.safe_load(match.group(1))
        body = match.group(2)
        return frontmatter, body

    def parse_markdown_entry(self, file_path: str) -> KnowledgeEntry:
        """Parse a single markdown file into a KnowledgeEntry."""
        path = Path(file_path)
        content = path.read_text(encoding="utf-8")
        meta, _ = self.parse_frontmatter(content)

        relative_path = str(path.relative_to(self.base_path))
        entry_id = meta.get("id", path.stem)

        return KnowledgeEntry(
            id=entry_id,
            title=meta.get("title", path.stem),
            category=KnowledgeCategory(
                meta.get("category", "investment_philosophy")
            ),
            author=KnowledgeAuthor(meta.get("author", "shared")),
            sources=meta.get("sources", []),
            related=meta.get("related", []),
            tags=meta.get("tags", []),
            summary=meta.get("summary", ""),
            content_path=relative_path,
        )

    def load_all_entries(self) -> list[KnowledgeEntry]:
        """Load all markdown entries from the knowledge base."""
        entries = []
        for md_file in self.base_path.rglob("*.md"):
            if md_file.name.startswith("_"):
                continue
            try:
                content = md_file.read_text(encoding="utf-8")
                if content.startswith("---"):
                    entries.append(self.parse_markdown_entry(str(md_file)))
            except Exception:
                continue
        return entries

    def load_json(self, relative_path: str) -> dict:
        """Load a JSON file from the knowledge base."""
        path = self.base_path / relative_path
        return json.loads(path.read_text(encoding="utf-8"))

    def build_topic_tree(self) -> list[TopicTreeNode]:
        """Build a hierarchical topic tree from the directory structure."""
        tree = []
        for author_dir in ["buffett", "munger", "shared"]:
            author_path = self.base_path / author_dir
            if not author_path.exists():
                continue
            author_node = TopicTreeNode(
                id=author_dir,
                label={"buffett": "巴菲特", "munger": "芒格", "shared": "共享框架"}[
                    author_dir
                ],
                children=self._build_subtree(author_path),
            )
            tree.append(author_node)
        return tree

    def _build_subtree(self, dir_path: Path) -> list[TopicTreeNode]:
        children = []
        for item in sorted(dir_path.iterdir()):
            if item.name.startswith(("_", ".")):
                continue
            if item.is_dir():
                node = TopicTreeNode(
                    id=item.name,
                    label=item.name.replace("-", " ").title(),
                    children=self._build_subtree(item),
                )
                children.append(node)
            elif item.suffix == ".md":
                try:
                    entry = self.parse_markdown_entry(str(item))
                    node = TopicTreeNode(
                        id=entry.id,
                        label=entry.title,
                        entry_id=entry.id,
                    )
                    children.append(node)
                except Exception:
                    continue
        return children
```

**Step 4: 安装 PyYAML 依赖**

在 `backend/requirements.txt` 中添加：
```
pyyaml==6.0.2
```

**Step 5: 运行测试，确认通过**

```bash
cd backend
pip install pyyaml
pytest tests/services/test_knowledge_loader.py -v
# Expected: 3 passed
```

---

## Task 5: 创建知识库 Markdown 模板

**Files:**
- Create: `backend/knowledge/buffett/cases/template.md`
- Create: `backend/knowledge/prompts/rag/retrieval-strategy.md`

**Step 1: 创建案例模板 `backend/knowledge/buffett/cases/template.md`**

```markdown
---
title: "[公司名称] 投资案例"
category: "case_study"
author: "buffett"
sources: []
related: []
tags: []
summary: ""
---

# [公司名称] 投资案例

## 背景
- 行业：
- 买入时间：
- 买入价格/估值：

## 买入逻辑
1. 护城河分析：
2. 管理层评估：
3. 估值判断：

## 持有过程
- 关键事件：
- 加仓/减仓决策：

## 结果
- 投资回报：
- 持有时间：

## 关键启示
1.
2.
3.

## 经典语录
> "引用" — 来源, 年份
```

**Step 2: 创建检索策略文档**

```markdown
---
title: "RAG 检索策略"
category: "framework"
author: "shared"
tags: ["rag", "retrieval", "technical"]
summary: "定义知识库检索的策略和上下文组装规则"
---

# RAG 检索策略

## 检索优先级
1. 精确匹配（topic id, quote id）
2. 语义相似度（ChromaDB 向量检索）
3. 标签匹配（tags 交集）
4. 关联推荐（related 字段）

## 上下文窗口分配
- System Prompt: ~500 tokens
- Persona Prompt: ~300 tokens
- RAG Context: ~2000 tokens
- User History: ~1000 tokens
- Response Budget: ~2000 tokens

## 检索参数
- top_k: 5 (默认检索前5个最相关文档)
- similarity_threshold: 0.7 (最低相似度阈值)
- max_context_length: 2000 tokens
```

---

## Task 6: 提交

```bash
git add .
git commit -m "feat: phase 2 - knowledge base structure, metadata schema, and loader service"
```

---

## Review 检查清单

- [ ] 知识库目录结构与设计文档一致
- [ ] Pydantic 模型覆盖所有知识类型
- [ ] frontmatter 解析正确处理中文内容
- [ ] `KnowledgeLoader` 所有测试通过
- [ ] 模板文件结构清晰可用
- [ ] 索引 JSON 文件有 `_template` 字段说明结构
