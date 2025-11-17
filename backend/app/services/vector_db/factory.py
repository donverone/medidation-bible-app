"""
Factory pour créer les adapters Vector DB
"""
from typing import Dict, Any
from app.core.config import settings
from app.services.vector_db.base import BaseVectorDBAdapter
from app.services.vector_db.chroma_adapter import ChromaDBAdapter
from app.services.vector_db.faiss_adapter import FAISSAdapter


def get_vector_db_adapter(db_type: str = None) -> BaseVectorDBAdapter:
    """
    Factory pour obtenir le bon adapter Vector DB

    Args:
        db_type: Type de Vector DB (chroma, faiss).
                Si None, utilise celui configuré dans settings.

    Returns:
        BaseVectorDBAdapter: L'adapter correspondant

    Raises:
        ValueError: Si le type n'est pas supporté
    """
    db_type = db_type or settings.VECTOR_DB_TYPE

    if db_type == "chroma":
        config = {
            "persist_dir": settings.CHROMA_PERSIST_DIR,
        }
        return ChromaDBAdapter(config)

    elif db_type == "faiss":
        config = {
            "index_path": settings.FAISS_INDEX_PATH,
            "dimension": 1536,  # Dimension par défaut (OpenAI embeddings)
        }
        return FAISSAdapter(config)

    else:
        raise ValueError(f"Vector DB type non supporté: {db_type}. Utilisez: chroma ou faiss")


# Instance globale de l'adapter (singleton pattern)
_vector_db_adapter: BaseVectorDBAdapter = None


async def get_current_vector_db_adapter() -> BaseVectorDBAdapter:
    """
    Retourne l'adapter Vector DB actuel (singleton)

    Returns:
        BaseVectorDBAdapter: L'adapter Vector DB actuel
    """
    global _vector_db_adapter
    if _vector_db_adapter is None:
        _vector_db_adapter = get_vector_db_adapter()
        await _vector_db_adapter.initialize()
    return _vector_db_adapter


def reset_vector_db_adapter():
    """Reset l'adapter Vector DB (utile pour les tests)"""
    global _vector_db_adapter
    _vector_db_adapter = None
