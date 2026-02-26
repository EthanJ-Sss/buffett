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
