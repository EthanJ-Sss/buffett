import sys
from pathlib import Path

# Add backend directory to sys.path to allow importing app
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.rag.indexer import KnowledgeIndexer
from app.config import settings

def main():
    print("Building knowledge base index...")
    
    embedding_function = None
    if not settings.openai_api_key:
        print("Warning: No OpenAI API key found. Using dummy embedding function for testing.")
        class DummyEmbeddingFunction:
            def __call__(self, input: list[str]) -> list[list[float]]:
                # Return random embeddings of dimension 1536 (OpenAI ada-002 size)
                return [[0.1] * 1536 for _ in input]
        embedding_function = DummyEmbeddingFunction()

    indexer = KnowledgeIndexer(
        knowledge_path=settings.knowledge_base_path,
        chroma_path=settings.chromadb_path,
        embedding_function=embedding_function
    )
    stats = indexer.build_index()
    print(f"Done! Indexed {stats['documents_indexed']} documents, "
          f"created {stats['chunks_created']} chunks.")

if __name__ == "__main__":
    main()
