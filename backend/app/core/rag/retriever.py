from dataclasses import dataclass

from app.core.rag.indexer import KnowledgeIndexer


@dataclass
class RetrievalResult:
    chunk_id: str
    text: str
    entry_id: str
    title: str
    author: str
    score: float
    metadata: dict


class RAGRetriever:
    def __init__(self, indexer: KnowledgeIndexer):
        self.indexer = indexer

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.0,
        author_filter: str | None = None,
    ) -> list[RetrievalResult]:
        """Retrieve relevant knowledge chunks for a query."""
        raw_results = self.indexer.search(
            query=query,
            n_results=top_k * 2,  # fetch more, then filter
            author_filter=author_filter,
        )

        results = []
        for r in raw_results:
            score = 1.0 - (r.get("distance", 0) or 0)
            if score < similarity_threshold:
                continue
            results.append(
                RetrievalResult(
                    chunk_id=r["id"],
                    text=r["text"],
                    entry_id=r["metadata"].get("entry_id", ""),
                    title=r["metadata"].get("title", ""),
                    author=r["metadata"].get("author", ""),
                    score=score,
                    metadata=r["metadata"],
                )
            )

        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]
