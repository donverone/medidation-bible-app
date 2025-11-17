"""
Endpoints de santé et métriques
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any
from app.core.config import settings
from app.services.rag.rag_service import RAGService
from app.api.dependencies import get_rag_service

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint

    Returns:
        Dict: Statut de l'application
    """
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "llm_provider": settings.LLM_PROVIDER,
        "vector_db_type": settings.VECTOR_DB_TYPE,
    }


@router.get("/metrics")
async def metrics(
    collection_name: str = "bible_verses",
    rag_service: RAGService = Depends(get_rag_service)
) -> Dict[str, Any]:
    """
    Récupère les métriques de l'application

    Args:
        collection_name: Nom de la collection
        rag_service: Service RAG

    Returns:
        Dict: Métriques
    """
    stats = await rag_service.get_collection_stats(collection_name)

    return {
        "status": "ok",
        "collection": stats,
        "config": {
            "chunk_size": settings.CHUNK_SIZE,
            "chunk_overlap": settings.CHUNK_OVERLAP,
            "top_k": settings.TOP_K_RESULTS,
            "temperature": settings.TEMPERATURE,
        }
    }


@router.get("/")
async def root() -> Dict[str, str]:
    """
    Root endpoint

    Returns:
        Dict: Message de bienvenue
    """
    return {
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health",
    }
