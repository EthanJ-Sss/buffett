from app.core.rag.retriever import RetrievalResult


class ContextBuilder:
    CHARS_PER_TOKEN = 2  # rough estimate for mixed Chinese/English

    def __init__(self, max_context_tokens: int = 2000):
        self.max_context_tokens = max_context_tokens

    def build_context(self, results: list[RetrievalResult]) -> str:
        """Assemble retrieval results into a context string for LLM."""
        if not results:
            return ""

        deduplicated = self._deduplicate(results)
        context_parts = []
        total_chars = 0
        max_chars = self.max_context_tokens * self.CHARS_PER_TOKEN

        for result in deduplicated:
            block = self._format_block(result)
            if total_chars + len(block) > max_chars:
                break
            context_parts.append(block)
            total_chars += len(block)

        return "\n\n".join(context_parts)

    def _format_block(self, result: RetrievalResult) -> str:
        return (
            f"[来源: {result.title}] [作者: {result.author}]\n"
            f"{result.text}"
        )

    def _deduplicate(
        self, results: list[RetrievalResult]
    ) -> list[RetrievalResult]:
        seen_texts = set()
        unique = []
        for r in results:
            text_key = r.text.strip()[:100]
            if text_key not in seen_texts:
                seen_texts.add(text_key)
                unique.append(r)
        return unique
