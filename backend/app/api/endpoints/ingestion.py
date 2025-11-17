"""
Endpoints d'ingestion de documents
"""
import os
import shutil
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from pydantic import BaseModel

from app.core.config import settings
from app.services.rag.rag_service import RAGService
from app.api.dependencies import get_rag_service

router = APIRouter(prefix="/ingest", tags=["Ingestion"])


class IngestRequest(BaseModel):
    """Requête d'ingestion"""
    file_path: str
    collection_name: str = "bible_verses"


class IngestResponse(BaseModel):
    """Réponse d'ingestion"""
    success: bool
    documents_processed: int
    chunks_created: int
    document_ids: list
    collection_name: str


@router.post("/upload", response_model=IngestResponse)
async def upload_and_ingest(
    file: UploadFile = File(...),
    collection_name: str = "bible_verses",
    rag_service: RAGService = Depends(get_rag_service)
) -> IngestResponse:
    """
    Upload et ingère un fichier

    Args:
        file: Fichier uploadé
        collection_name: Nom de la collection
        rag_service: Service RAG

    Returns:
        IngestResponse: Résultat de l'ingestion
    """
    # Vérifier l'extension
    file_extension = os.path.splitext(file.filename)[1].lower().replace(".", "")
    if file_extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Format de fichier non supporté. Formats acceptés: {settings.ALLOWED_EXTENSIONS}"
        )

    # Créer le répertoire d'upload si nécessaire
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Sauvegarder le fichier
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # Ingérer le fichier
        result = await rag_service.ingest_file(
            file_path=file_path,
            collection_name=collection_name
        )

        return IngestResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'ingestion: {str(e)}")

    finally:
        # Nettoyer le fichier temporaire
        if os.path.exists(file_path):
            os.remove(file_path)


@router.post("/file", response_model=IngestResponse)
async def ingest_file(
    request: IngestRequest,
    rag_service: RAGService = Depends(get_rag_service)
) -> IngestResponse:
    """
    Ingère un fichier depuis un chemin local

    Args:
        request: Requête d'ingestion
        rag_service: Service RAG

    Returns:
        IngestResponse: Résultat de l'ingestion
    """
    if not os.path.exists(request.file_path):
        raise HTTPException(status_code=404, detail="Fichier non trouvé")

    try:
        result = await rag_service.ingest_file(
            file_path=request.file_path,
            collection_name=request.collection_name
        )

        return IngestResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'ingestion: {str(e)}")
