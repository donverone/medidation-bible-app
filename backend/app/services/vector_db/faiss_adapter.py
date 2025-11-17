"""
Adapter pour FAISS (Facebook AI Similarity Search)
"""
from typing import List, Dict, Any, Optional
import os
import json
import pickle
import numpy as np
import faiss

from app.services.vector_db.base import (
    BaseVectorDBAdapter,
    Document,
    SearchResult,
)


class FAISSAdapter(BaseVectorDBAdapter):
    """Adapter pour FAISS"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.index_path = config.get("index_path", "./faiss_index")
        self.dimension = config.get("dimension", 1536)  # Dimension par défaut pour OpenAI embeddings
        self.collections: Dict[str, Dict[str, Any]] = {}

    async def initialize(self):
        """Initialise FAISS"""
        os.makedirs(self.index_path, exist_ok=True)

        # Charger les collections existantes
        collections_file = os.path.join(self.index_path, "collections.json")
        if os.path.exists(collections_file):
            with open(collections_file, "r", encoding="utf-8") as f:
                collection_names = json.load(f)

            for name in collection_names:
                self._load_collection(name)

    def _get_or_create_collection(self, collection_name: str):
        """Obtient ou crée une collection"""
        if collection_name not in self.collections:
            # Créer un nouvel index FAISS
            index = faiss.IndexFlatIP(self.dimension)  # Inner Product (pour similarité cosine)

            self.collections[collection_name] = {
                "index": index,
                "documents": {},  # document_id -> Document
                "id_to_idx": {},  # document_id -> index position
                "idx_to_id": {},  # index position -> document_id
            }

        return self.collections[collection_name]

    def _load_collection(self, collection_name: str):
        """Charge une collection depuis le disque"""
        collection_dir = os.path.join(self.index_path, collection_name)
        if not os.path.exists(collection_dir):
            return

        # Charger l'index FAISS
        index_file = os.path.join(collection_dir, "index.faiss")
        if os.path.exists(index_file):
            index = faiss.read_index(index_file)
        else:
            index = faiss.IndexFlatIP(self.dimension)

        # Charger les documents et mappings
        docs_file = os.path.join(collection_dir, "documents.pkl")
        if os.path.exists(docs_file):
            with open(docs_file, "rb") as f:
                data = pickle.load(f)
                documents = data.get("documents", {})
                id_to_idx = data.get("id_to_idx", {})
                idx_to_id = data.get("idx_to_id", {})
        else:
            documents = {}
            id_to_idx = {}
            idx_to_id = {}

        self.collections[collection_name] = {
            "index": index,
            "documents": documents,
            "id_to_idx": id_to_idx,
            "idx_to_id": idx_to_id,
        }

    def _save_collection(self, collection_name: str):
        """Sauvegarde une collection sur le disque"""
        collection_dir = os.path.join(self.index_path, collection_name)
        os.makedirs(collection_dir, exist_ok=True)

        collection = self.collections[collection_name]

        # Sauvegarder l'index FAISS
        index_file = os.path.join(collection_dir, "index.faiss")
        faiss.write_index(collection["index"], index_file)

        # Sauvegarder les documents et mappings
        docs_file = os.path.join(collection_dir, "documents.pkl")
        with open(docs_file, "wb") as f:
            pickle.dump({
                "documents": collection["documents"],
                "id_to_idx": collection["id_to_idx"],
                "idx_to_id": collection["idx_to_id"],
            }, f)

        # Mettre à jour la liste des collections
        self._save_collections_list()

    def _save_collections_list(self):
        """Sauvegarde la liste des collections"""
        collections_file = os.path.join(self.index_path, "collections.json")
        with open(collections_file, "w", encoding="utf-8") as f:
            json.dump(list(self.collections.keys()), f)

    async def add_documents(
        self,
        documents: List[Document],
        collection_name: str = "default"
    ) -> List[str]:
        """Ajoute des documents à FAISS"""
        collection = self._get_or_create_collection(collection_name)

        embeddings = []
        ids = []

        for doc in documents:
            if not doc.embedding:
                raise ValueError(f"Document {doc.id} must have an embedding")

            # Vérifier la dimension
            if len(doc.embedding) != self.dimension:
                self.dimension = len(doc.embedding)
                # Recréer l'index avec la bonne dimension
                if collection["index"].ntotal == 0:
                    collection["index"] = faiss.IndexFlatIP(self.dimension)

            embeddings.append(doc.embedding)
            ids.append(doc.id)

            # Stocker le document
            collection["documents"][doc.id] = doc

        # Normaliser les embeddings pour utiliser le produit scalaire comme similarité cosine
        embeddings_array = np.array(embeddings, dtype=np.float32)
        faiss.normalize_L2(embeddings_array)

        # Ajouter à l'index FAISS
        start_idx = collection["index"].ntotal
        collection["index"].add(embeddings_array)

        # Mettre à jour les mappings
        for i, doc_id in enumerate(ids):
            idx = start_idx + i
            collection["id_to_idx"][doc_id] = idx
            collection["idx_to_id"][idx] = doc_id

        # Sauvegarder
        self._save_collection(collection_name)

        return ids

    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        collection_name: str = "default",
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """Recherche dans FAISS"""
        collection = self._get_or_create_collection(collection_name)

        if collection["index"].ntotal == 0:
            return []

        # Normaliser le query embedding
        query_array = np.array([query_embedding], dtype=np.float32)
        faiss.normalize_L2(query_array)

        # Rechercher
        scores, indices = collection["index"].search(query_array, min(top_k, collection["index"].ntotal))

        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1:  # FAISS retourne -1 si pas assez de résultats
                continue

            doc_id = collection["idx_to_id"].get(int(idx))
            if doc_id is None:
                continue

            document = collection["documents"].get(doc_id)
            if document is None:
                continue

            # Appliquer les filtres de métadonnées
            if filter_metadata:
                matches = all(
                    document.metadata.get(key) == value
                    for key, value in filter_metadata.items()
                )
                if not matches:
                    continue

            results.append(SearchResult(
                document=document,
                score=float(scores[0][i])
            ))

        return results

    async def delete_documents(
        self,
        document_ids: List[str],
        collection_name: str = "default"
    ) -> bool:
        """Supprime des documents (rebuild l'index)"""
        collection = self._get_or_create_collection(collection_name)

        # FAISS ne supporte pas la suppression directe, il faut rebuild l'index
        remaining_docs = [
            doc for doc_id, doc in collection["documents"].items()
            if doc_id not in document_ids
        ]

        # Recréer la collection
        collection["index"] = faiss.IndexFlatIP(self.dimension)
        collection["documents"] = {}
        collection["id_to_idx"] = {}
        collection["idx_to_id"] = {}

        if remaining_docs:
            await self.add_documents(remaining_docs, collection_name)
        else:
            self._save_collection(collection_name)

        return True

    async def get_document(
        self,
        document_id: str,
        collection_name: str = "default"
    ) -> Optional[Document]:
        """Récupère un document par son ID"""
        collection = self._get_or_create_collection(collection_name)
        return collection["documents"].get(document_id)

    async def list_collections(self) -> List[str]:
        """Liste toutes les collections"""
        return list(self.collections.keys())

    async def delete_collection(self, collection_name: str) -> bool:
        """Supprime une collection"""
        if collection_name in self.collections:
            del self.collections[collection_name]

            # Supprimer du disque
            collection_dir = os.path.join(self.index_path, collection_name)
            if os.path.exists(collection_dir):
                import shutil
                shutil.rmtree(collection_dir)

            self._save_collections_list()
            return True

        return False

    async def get_stats(self, collection_name: str = "default") -> Dict[str, Any]:
        """Retourne les statistiques de la collection"""
        collection = self._get_or_create_collection(collection_name)

        return {
            "collection_name": collection_name,
            "document_count": collection["index"].ntotal,
            "dimension": self.dimension,
        }
