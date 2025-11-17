"""
Dépendances pour les endpoints
"""
from app.services.rag.rag_service import RAGService


async def get_rag_service() -> RAGService:
    """
    Dépendance pour obtenir le service RAG

    Returns:
        RAGService: Instance du service RAG
    """
    return RAGService()
