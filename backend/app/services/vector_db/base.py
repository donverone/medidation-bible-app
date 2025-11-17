"""
Interface de base pour les adapters Vector DB
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class Document(BaseModel):
    """Document avec contenu et métadonnées"""
    id: str
    content: str
    metadata: Dict[str, Any] = {}
    embedding: Optional[List[float]] = None


class SearchResult(BaseModel):
    """Résultat de recherche"""
    document: Document
    score: float


class BaseVectorDBAdapter(ABC):
    """Interface de base pour tous les adapters Vector DB"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialise l'adapter avec la configuration

        Args:
            config: Configuration spécifique au Vector DB
        """
        self.config = config

    @abstractmethod
    async def initialize(self):
        """Initialise la base de données vectorielle"""
        pass

    @abstractmethod
    async def add_documents(
        self,
        documents: List[Document],
        collection_name: str = "default"
    ) -> List[str]:
        """
        Ajoute des documents à la base vectorielle

        Args:
            documents: Liste de documents avec embeddings
            collection_name: Nom de la collection

        Returns:
            List[str]: IDs des documents ajoutés
        """
        pass

    @abstractmethod
    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        collection_name: str = "default",
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """
        Recherche les documents les plus similaires

        Args:
            query_embedding: Embedding de la requête
            top_k: Nombre de résultats à retourner
            collection_name: Nom de la collection
            filter_metadata: Filtres sur les métadonnées

        Returns:
            List[SearchResult]: Résultats de recherche
        """
        pass

    @abstractmethod
    async def delete_documents(
        self,
        document_ids: List[str],
        collection_name: str = "default"
    ) -> bool:
        """
        Supprime des documents

        Args:
            document_ids: IDs des documents à supprimer
            collection_name: Nom de la collection

        Returns:
            bool: True si succès
        """
        pass

    @abstractmethod
    async def get_document(
        self,
        document_id: str,
        collection_name: str = "default"
    ) -> Optional[Document]:
        """
        Récupère un document par son ID

        Args:
            document_id: ID du document
            collection_name: Nom de la collection

        Returns:
            Optional[Document]: Document trouvé ou None
        """
        pass

    @abstractmethod
    async def list_collections(self) -> List[str]:
        """
        Liste toutes les collections

        Returns:
            List[str]: Noms des collections
        """
        pass

    @abstractmethod
    async def delete_collection(self, collection_name: str) -> bool:
        """
        Supprime une collection

        Args:
            collection_name: Nom de la collection

        Returns:
            bool: True si succès
        """
        pass

    @abstractmethod
    async def get_stats(self, collection_name: str = "default") -> Dict[str, Any]:
        """
        Retourne les statistiques de la collection

        Args:
            collection_name: Nom de la collection

        Returns:
            Dict[str, Any]: Statistiques
        """
        pass
