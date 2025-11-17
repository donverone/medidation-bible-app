"""
Endpoints de recherche
"""
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.services.rag.rag_service import RAGService
from app.api.dependencies import get_rag_service

router = APIRouter(prefix="/search", tags=["Search"])


class SearchRequest(BaseModel):
    """Requête de recherche"""
    query: str
    top_k: Optional[int] = None
    collection_name: str = "bible_verses"
    filter_metadata: Optional[Dict[str, Any]] = None


class SearchResultItem(BaseModel):
    """Item de résultat de recherche"""
    content: str
    metadata: Dict[str, Any]
    score: float


class SearchResponse(BaseModel):
    """Réponse de recherche"""
    query: str
    results: List[SearchResultItem]
    count: int


@router.post("/", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    rag_service: RAGService = Depends(get_rag_service)
) -> SearchResponse:
    """
    Recherche des passages bibliques pertinents

    Args:
        request: Requête de recherche
        rag_service: Service RAG

    Returns:
        SearchResponse: Résultats de recherche
    """
    results = await rag_service.search(
        query=request.query,
        top_k=request.top_k,
        collection_name=request.collection_name,
        filter_metadata=request.filter_metadata
    )

    search_results = [
        SearchResultItem(
            content=result.document.content,
            metadata=result.document.metadata,
            score=result.score
        )
        for result in results
    ]

    return SearchResponse(
        query=request.query,
        results=search_results,
        count=len(search_results)
    )


@router.get("/", response_model=SearchResponse)
async def search_get(
    q: str = Query(..., description="Requête de recherche"),
    top_k: int = Query(5, description="Nombre de résultats"),
    collection_name: str = Query("bible_verses", description="Nom de la collection"),
    rag_service: RAGService = Depends(get_rag_service)
) -> SearchResponse:
    """
    Recherche des passages bibliques (GET)

    Args:
        q: Requête de recherche
        top_k: Nombre de résultats
        collection_name: Nom de la collection
        rag_service: Service RAG

    Returns:
        SearchResponse: Résultats de recherche
    """
    results = await rag_service.search(
        query=q,
        top_k=top_k,
        collection_name=collection_name
    )

    search_results = [
        SearchResultItem(
            content=result.document.content,
            metadata=result.document.metadata,
            score=result.score
        )
        for result in results
    ]

    return SearchResponse(
        query=q,
        results=search_results,
        count=len(search_results)
    )
