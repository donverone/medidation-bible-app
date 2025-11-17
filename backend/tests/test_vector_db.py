"""
Tests pour les adapters Vector DB
"""
import pytest
from app.services.vector_db.base import Document
from app.services.vector_db.factory import get_vector_db_adapter


class TestVectorDBFactory:
    """Tests pour la factory Vector DB"""

    def test_get_chroma_adapter(self):
        """Test création adapter Chroma"""
        adapter = get_vector_db_adapter("chroma")
        assert adapter is not None

    def test_get_faiss_adapter(self):
        """Test création adapter FAISS"""
        adapter = get_vector_db_adapter("faiss")
        assert adapter is not None

    def test_invalid_db_type(self):
        """Test type de DB invalide"""
        with pytest.raises(ValueError):
            get_vector_db_adapter("invalid_db")


@pytest.mark.asyncio
class TestVectorDBOperations:
    """Tests pour les opérations Vector DB"""

    async def test_create_document(self):
        """Test création d'un document"""
        doc = Document(
            id="test-1",
            content="Test content",
            metadata={"source": "test"},
            embedding=[0.1, 0.2, 0.3]
        )

        assert doc.id == "test-1"
        assert doc.content == "Test content"
        assert len(doc.embedding) == 3
