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
    # If OpenAI key is present, KnowledgeIndexer will automatically use it.
    # If not, it will default to Chroma's default embedding (all-MiniLM-L6-v2).
    # We don't need to force a dummy embedding here unless we specifically want to test the 1536 dimension without an API key.
    # For consistency with the API (which defaults to None/Chroma default when no key), we should let it default.
    
    if not settings.openai_api_key:
        print("Warning: No OpenAI API key found. Using default Chroma embedding (all-MiniLM-L6-v2).")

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
