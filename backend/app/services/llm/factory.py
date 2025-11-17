"""
Factory pour créer les adapters LLM selon le provider configuré
"""
from typing import Dict, Any
from app.core.config import settings
from app.services.llm.base import BaseLLMAdapter
from app.services.llm.openai_adapter import OpenAIAdapter
from app.services.llm.gemini_adapter import GeminiAdapter
from app.services.llm.openrouter_adapter import OpenRouterAdapter


def get_llm_adapter(provider: str = None) -> BaseLLMAdapter:
    """
    Factory pour obtenir le bon adapter LLM selon le provider

    Args:
        provider: Provider à utiliser (openai, gemini, openrouter).
                 Si None, utilise celui configuré dans settings.

    Returns:
        BaseLLMAdapter: L'adapter correspondant au provider

    Raises:
        ValueError: Si le provider n'est pas supporté
    """
    provider = provider or settings.LLM_PROVIDER

    if provider == "openai":
        config = {
            "api_key": settings.OPENAI_API_KEY,
            "model": settings.OPENAI_MODEL,
            "embedding_model": settings.OPENAI_EMBEDDING_MODEL,
        }
        return OpenAIAdapter(config)

    elif provider == "gemini":
        config = {
            "api_key": settings.GEMINI_API_KEY,
            "model": settings.GEMINI_MODEL,
            "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
        }
        return GeminiAdapter(config)

    elif provider == "openrouter":
        config = {
            "api_key": settings.OPENROUTER_API_KEY,
            "model": settings.OPENROUTER_MODEL,
            "base_url": settings.OPENROUTER_BASE_URL,
            "embedding_model": "openai/text-embedding-3-small",
        }
        return OpenRouterAdapter(config)

    else:
        raise ValueError(f"Provider non supporté: {provider}. Utilisez: openai, gemini, ou openrouter")


# Instance globale de l'adapter (singleton pattern)
_llm_adapter: BaseLLMAdapter = None


def get_current_llm_adapter() -> BaseLLMAdapter:
    """
    Retourne l'adapter LLM actuel (singleton)

    Returns:
        BaseLLMAdapter: L'adapter LLM actuel
    """
    global _llm_adapter
    if _llm_adapter is None:
        _llm_adapter = get_llm_adapter()
    return _llm_adapter


def reset_llm_adapter():
    """Reset l'adapter LLM (utile pour les tests)"""
    global _llm_adapter
    _llm_adapter = None
