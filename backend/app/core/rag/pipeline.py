from app.core.rag.retriever import RAGRetriever
from app.core.rag.context_builder import ContextBuilder


class RAGPipeline:
    def __init__(
        self,
        retriever: RAGRetriever,
        max_context_tokens: int = 2000,
    ):
        self.retriever = retriever
        self.context_builder = ContextBuilder(max_context_tokens)

    def process(
        self,
        query: str,
        top_k: int = 5,
        author_filter: str | None = None,
    ) -> dict:
        """Full RAG pipeline: query -> retrieve -> build context."""
        results = self.retriever.retrieve(
            query=query,
            top_k=top_k,
            author_filter=author_filter,
        )

        context = self.context_builder.build_context(results)

        sources = [
            {"entry_id": r.entry_id, "title": r.title, "score": r.score}
            for r in results
        ]

        return {
            "query": query,
            "context": context,
            "sources": sources,
            "num_results": len(results),
        }
