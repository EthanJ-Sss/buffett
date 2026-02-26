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
