from pathlib import Path
import chromadb.utils.embedding_functions as embedding_functions

from app.core.rag.chroma_client import ChromaManager
from app.core.rag.chunker import MarkdownChunker
from app.services.knowledge_loader import KnowledgeLoader
from app.config import settings

COLLECTION_NAME = "knowledge_base"


class KnowledgeIndexer:
    def __init__(
        self,
        knowledge_path: str,
        chroma_path: str = "./data/chromadb",
        chunk_size: int = 500,
        embedding_function=None,
    ):
        self.loader = KnowledgeLoader(knowledge_path)
        self.chroma = ChromaManager(persist_directory=chroma_path)
        self.chunker = MarkdownChunker(chunk_size=chunk_size)
        self.collection_name = COLLECTION_NAME
        
        if embedding_function:
            self.embedding_function = embedding_function
        elif settings.openai_api_key:
            self.embedding_function = embedding_functions.OpenAIEmbeddingFunction(
                api_key=settings.openai_api_key,
                model_name="text-embedding-3-small"
            )
        else:
            self.embedding_function = embedding_functions.DefaultEmbeddingFunction()

    def build_index(self) -> dict:
        """Build vector index from all knowledge base documents."""
        self.chroma.get_or_create_collection(
            self.collection_name, 
            embedding_function=self.embedding_function
        )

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

            ids = [f"{entry.author.value}_{entry.id}_chunk_{i}" for i in range(len(chunks))]

            self.chroma.add_documents(
                collection_name=self.collection_name,
                documents=[c.text for c in chunks],
                metadatas=[c.metadata for c in chunks],
                # Use author_entry_id to ensure uniqueness across authors
                ids=ids,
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
        if results and results.get("ids"):
             for i, doc_id in enumerate(results["ids"][0]):
                search_results.append({
                    "id": doc_id,
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if results.get("distances") else None,
                })

        return search_results
