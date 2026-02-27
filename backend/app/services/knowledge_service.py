from app.services.knowledge_loader import KnowledgeLoader
from app.core.rag.indexer import KnowledgeIndexer
from app.models.knowledge import TopicTreeNode, KnowledgeEntry, Quote
from app.models.api_responses import SearchResultItem


class KnowledgeService:
    def __init__(self, loader: KnowledgeLoader, indexer: KnowledgeIndexer):
        self.loader = loader
        self.indexer = indexer

    def get_topic_tree(self) -> list[TopicTreeNode]:
        return self.loader.build_topic_tree()

    def get_topic_detail(self, topic_id: str) -> dict:
        entries = self.loader.load_all_entries()
        entry = next((e for e in entries if e.id == topic_id), None)
        if not entry:
            return None

        content = ""
        file_path = self.loader.base_path / entry.content_path
        if file_path.exists():
            raw = file_path.read_text(encoding="utf-8")
            _, content = self.loader.parse_frontmatter(raw)

        related = [e for e in entries if e.id in entry.related]

        return {
            "entry": entry,
            "content": content,
            "related_entries": related,
        }

    def search(self, query: str, limit: int = 10) -> list[SearchResultItem]:
        raw_results = self.indexer.search(query, n_results=limit)
        results = []
        seen_entries = set()

        for r in raw_results:
            entry_id = r["metadata"].get("entry_id", "")
            if entry_id in seen_entries:
                continue
            seen_entries.add(entry_id)
            results.append(
                SearchResultItem(
                    entry_id=entry_id,
                    title=r["metadata"].get("title", ""),
                    summary=r["text"][:200],
                    score=1.0 - (r.get("distance", 0) or 0),
                    author=r["metadata"].get("author", ""),
                )
            )

        return results

    def get_quotes(self, topic: str | None = None) -> list[dict]:
        try:
            data = self.loader.load_json("shared/quotes/by-topic.json")
            all_quotes = []
            for topic_key, topic_data in data.get("topics", {}).items():
                if topic and topic != topic_key:
                    continue
                all_quotes.extend(topic_data.get("quotes", []))
            return all_quotes
        except Exception:
            return []

    def get_cases(self, author: str | None = None) -> list[dict]:
        entries = self.loader.load_all_entries()
        cases = [
            e for e in entries
            if e.category.value == "case_study"
            and (not author or e.author.value == author)
        ]
        return cases

    def get_timeline(self) -> list[dict]:
        try:
            data = self.loader.load_json("buffett/letters/index.json")
            return data.get("letters", [])
        except Exception:
            return []

    def get_mental_models(self) -> list[dict]:
        try:
            data = self.loader.load_json("munger/mental-models/index.json")
            return data.get("mental_models", [])
        except Exception:
            return []
