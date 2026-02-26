import chromadb
from chromadb.config import Settings as ChromaSettings


class ChromaManager:
    def __init__(self, persist_directory: str = "./data/chromadb"):
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self._collections: dict[str, chromadb.Collection] = {}

    def get_or_create_collection(
        self, name: str, embedding_function=None
    ) -> chromadb.Collection:
        collection = self.client.get_or_create_collection(
            name=name,
            embedding_function=embedding_function,
        )
        self._collections[name] = collection
        return collection

    def add_documents(
        self,
        collection_name: str,
        documents: list[str],
        metadatas: list[dict] | None = None,
        ids: list[str] | None = None,
    ):
        collection = self._get_collection(collection_name)
        collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
        )

    def query(
        self,
        collection_name: str,
        query_texts: list[str],
        n_results: int = 5,
        where: dict | None = None,
    ) -> dict:
        collection = self._get_collection(collection_name)
        kwargs = {
            "query_texts": query_texts,
            "n_results": n_results,
        }
        if where:
            kwargs["where"] = where
        return collection.query(**kwargs)

    def delete_collection(self, name: str):
        self.client.delete_collection(name)
        self._collections.pop(name, None)

    def _get_collection(self, name: str) -> chromadb.Collection:
        if name not in self._collections:
            self._collections[name] = self.client.get_collection(name)
        return self._collections[name]
