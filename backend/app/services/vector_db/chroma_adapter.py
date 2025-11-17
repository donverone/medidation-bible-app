"""
Adapter pour ChromaDB
"""
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings

from app.services.vector_db.base import (
    BaseVectorDBAdapter,
    Document,
    SearchResult,
)


class ChromaDBAdapter(BaseVectorDBAdapter):
    """Adapter pour ChromaDB"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.persist_dir = config.get("persist_dir", "./chroma_db")
        self.client = None

    async def initialize(self):
        """Initialise ChromaDB"""
        self.client = chromadb.PersistentClient(
            path=self.persist_dir,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True,
            )
        )

    def _get_or_create_collection(self, collection_name: str):
        """Obtient ou crée une collection"""
        if self.client is None:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")

        return self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    async def add_documents(
        self,
        documents: List[Document],
        collection_name: str = "default"
    ) -> List[str]:
        """Ajoute des documents à ChromaDB"""
        collection = self._get_or_create_collection(collection_name)

        ids = [doc.id for doc in documents]
        embeddings = [doc.embedding for doc in documents if doc.embedding]
        metadatas = [doc.metadata for doc in documents]
        documents_text = [doc.content for doc in documents]

        if not embeddings or len(embeddings) != len(documents):
            raise ValueError("All documents must have embeddings")

        collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents_text,
        )

        return ids

    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        collection_name: str = "default",
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """Recherche dans ChromaDB"""
        collection = self._get_or_create_collection(collection_name)

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_metadata if filter_metadata else None,
        )

        search_results = []
        if results["ids"] and len(results["ids"]) > 0:
            for i, doc_id in enumerate(results["ids"][0]):
                document = Document(
                    id=doc_id,
                    content=results["documents"][0][i],
                    metadata=results["metadatas"][0][i] if results["metadatas"] else {},
                    embedding=results["embeddings"][0][i] if results.get("embeddings") else None,
                )

                # ChromaDB retourne une distance, on la convertit en score de similarité
                # Distance cosine: score = 1 - distance
                distance = results["distances"][0][i] if results.get("distances") else 0
                score = 1.0 - distance

                search_results.append(SearchResult(document=document, score=score))

        return search_results

    async def delete_documents(
        self,
        document_ids: List[str],
        collection_name: str = "default"
    ) -> bool:
        """Supprime des documents de ChromaDB"""
        collection = self._get_or_create_collection(collection_name)
        collection.delete(ids=document_ids)
        return True

    async def get_document(
        self,
        document_id: str,
        collection_name: str = "default"
    ) -> Optional[Document]:
        """Récupère un document par son ID"""
        collection = self._get_or_create_collection(collection_name)

        results = collection.get(ids=[document_id], include=["documents", "metadatas", "embeddings"])

        if results["ids"] and len(results["ids"]) > 0:
            return Document(
                id=results["ids"][0],
                content=results["documents"][0],
                metadata=results["metadatas"][0] if results["metadatas"] else {},
                embedding=results["embeddings"][0] if results.get("embeddings") else None,
            )

        return None

    async def list_collections(self) -> List[str]:
        """Liste toutes les collections"""
        if self.client is None:
            raise RuntimeError("ChromaDB not initialized")

        collections = self.client.list_collections()
        return [col.name for col in collections]

    async def delete_collection(self, collection_name: str) -> bool:
        """Supprime une collection"""
        if self.client is None:
            raise RuntimeError("ChromaDB not initialized")

        try:
            self.client.delete_collection(name=collection_name)
            return True
        except Exception:
            return False

    async def get_stats(self, collection_name: str = "default") -> Dict[str, Any]:
        """Retourne les statistiques de la collection"""
        collection = self._get_or_create_collection(collection_name)
        count = collection.count()

        return {
            "collection_name": collection_name,
            "document_count": count,
            "metadata": collection.metadata,
        }
