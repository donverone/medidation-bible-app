"""
Endpoints de chat avec RAG
"""
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.llm.base import Message
from app.services.rag.rag_service import RAGService
from app.api.dependencies import get_rag_service

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    """Requête de chat"""
    query: str
    collection_name: str = "bible_verses"
    conversation_history: Optional[List[Dict[str, str]]] = None
    system_prompt: Optional[str] = None
    stream: bool = False


class SourceItem(BaseModel):
    """Source citée"""
    index: int
    content: str
    metadata: Dict[str, Any]
    score: float


class ChatResponse(BaseModel):
    """Réponse de chat"""
    answer: str
    sources: List[SourceItem]
    model: str
    usage: Optional[Dict[str, int]] = None


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Chat avec RAG - pose une question et reçois une réponse basée sur les Écritures

    Args:
        request: Requête de chat
        rag_service: Service RAG

    Returns:
        ChatResponse ou StreamingResponse: Réponse du chat
    """
    # Convertir l'historique en objets Message si présent
    conversation_history = None
    if request.conversation_history:
        conversation_history = [
            Message(role=msg["role"], content=msg["content"])
            for msg in request.conversation_history
        ]

    # Mode streaming
    if request.stream:
        async def generate():
            async for chunk in rag_service.stream_chat(
                query=request.query,
                collection_name=request.collection_name,
                conversation_history=conversation_history,
                system_prompt=request.system_prompt
            ):
                yield chunk

        return StreamingResponse(generate(), media_type="text/plain")

    # Mode normal
    result = await rag_service.chat(
        query=request.query,
        collection_name=request.collection_name,
        conversation_history=conversation_history,
        system_prompt=request.system_prompt
    )

    sources = [
        SourceItem(**source)
        for source in result["sources"]
    ]

    return ChatResponse(
        answer=result["answer"],
        sources=sources,
        model=result["model"],
        usage=result.get("usage")
    )


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Chat avec RAG en streaming

    Args:
        request: Requête de chat
        rag_service: Service RAG

    Returns:
        StreamingResponse: Réponse streamée
    """
    conversation_history = None
    if request.conversation_history:
        conversation_history = [
            Message(role=msg["role"], content=msg["content"])
            for msg in request.conversation_history
        ]

    async def generate():
        async for chunk in rag_service.stream_chat(
            query=request.query,
            collection_name=request.collection_name,
            conversation_history=conversation_history,
            system_prompt=request.system_prompt
        ):
            yield chunk

    return StreamingResponse(generate(), media_type="text/plain")
