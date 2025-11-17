"""
Tests pour le module d'ingestion
"""
import pytest
from app.services.ingestion.text_splitter import TextSplitter


class TestTextSplitter:
    """Tests pour le TextSplitter"""

    def test_split_short_text(self):
        """Test split d'un texte court"""
        splitter = TextSplitter(chunk_size=100, chunk_overlap=10)
        text = "This is a short text."

        chunks = splitter.split_text(text)

        assert len(chunks) == 1
        assert chunks[0] == text

    def test_split_long_text(self):
        """Test split d'un texte long"""
        splitter = TextSplitter(chunk_size=50, chunk_overlap=10)
        text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 10

        chunks = splitter.split_text(text)

        assert len(chunks) > 1
        # Vérifier que chaque chunk ne dépasse pas la taille maximale
        for chunk in chunks:
            assert len(chunk) <= 60  # chunk_size + marge

    def test_split_documents(self):
        """Test split de documents avec métadonnées"""
        splitter = TextSplitter(chunk_size=50, chunk_overlap=10)
        documents = [
            {
                "content": "First document content.",
                "metadata": {"source": "doc1"}
            },
            {
                "content": "Second document with much longer content that should be split into multiple chunks.",
                "metadata": {"source": "doc2"}
            }
        ]

        chunked = splitter.split_documents(documents)

        assert len(chunked) >= 2
        # Vérifier que les métadonnées sont préservées
        assert all("chunk_index" in doc["metadata"] for doc in chunked)
        assert all("total_chunks" in doc["metadata"] for doc in chunked)

    def test_empty_text(self):
        """Test avec texte vide"""
        splitter = TextSplitter(chunk_size=100, chunk_overlap=10)

        chunks = splitter.split_text("")

        assert chunks == []
