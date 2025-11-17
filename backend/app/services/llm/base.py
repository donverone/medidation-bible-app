"""
Interface de base pour les adapters LLM (Pattern Strategy)
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class Message(BaseModel):
    """Message pour le chat"""
    role: str  # system, user, assistant
    content: str


class CompletionRequest(BaseModel):
    """Requête de completion"""
    messages: List[Message]
    temperature: float = 0.7
    max_tokens: int = 1000
    stream: bool = False


class CompletionResponse(BaseModel):
    """Réponse de completion"""
    content: str
    model: str
    usage: Optional[Dict[str, int]] = None
    finish_reason: Optional[str] = None


class EmbeddingRequest(BaseModel):
    """Requête d'embedding"""
    texts: List[str]
    model: Optional[str] = None


class EmbeddingResponse(BaseModel):
    """Réponse d'embedding"""
    embeddings: List[List[float]]
    model: str
    usage: Optional[Dict[str, int]] = None


class BaseLLMAdapter(ABC):
    """Interface de base pour tous les adapters LLM"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialise l'adapter avec la configuration

        Args:
            config: Configuration spécifique au provider (API key, model, etc.)
        """
        self.config = config

    @abstractmethod
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """
        Génère une completion à partir d'une liste de messages

        Args:
            request: Requête de completion

        Returns:
            CompletionResponse: Réponse du modèle
        """
        pass

    @abstractmethod
    async def embed(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """
        Génère des embeddings pour une liste de textes

        Args:
            request: Requête d'embedding

        Returns:
            EmbeddingResponse: Embeddings générés
        """
        pass

    @abstractmethod
    async def stream_complete(self, request: CompletionRequest):
        """
        Génère une completion en streaming

        Args:
            request: Requête de completion

        Yields:
            str: Chunks de texte au fur et à mesure
        """
        pass

    def validate_config(self) -> bool:
        """Valide la configuration de l'adapter"""
        return True
