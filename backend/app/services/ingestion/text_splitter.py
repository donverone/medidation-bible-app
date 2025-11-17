"""
Text splitter pour le chunking sémantique
"""
from typing import List, Dict, Any
import re


class TextSplitter:
    """Splitter de texte avec chunking sémantique"""

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        Initialise le text splitter

        Args:
            chunk_size: Taille maximale d'un chunk en caractères
            chunk_overlap: Nombre de caractères de chevauchement entre chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text: str) -> List[str]:
        """
        Split un texte en chunks avec overlap

        Args:
            text: Texte à splitter

        Returns:
            List[str]: Liste de chunks
        """
        if not text or len(text) <= self.chunk_size:
            return [text] if text else []

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # Si on n'est pas à la fin, essayer de couper à un séparateur naturel
            if end < len(text):
                # Chercher le dernier point, point d'exclamation ou point d'interrogation
                last_sentence = max(
                    text.rfind(".", start, end),
                    text.rfind("!", start, end),
                    text.rfind("?", start, end),
                )

                # Sinon chercher le dernier espace
                if last_sentence == -1:
                    last_sentence = text.rfind(" ", start, end)

                # Si on a trouvé un bon endroit pour couper
                if last_sentence > start:
                    end = last_sentence + 1

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Avancer en tenant compte de l'overlap
            start = end - self.chunk_overlap if end < len(text) else end

        return chunks

    def split_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Split une liste de documents en chunks

        Args:
            documents: Liste de documents avec 'content' et 'metadata'

        Returns:
            List[Dict[str, Any]]: Liste de chunks avec métadonnées
        """
        chunked_documents = []

        for doc in documents:
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})

            chunks = self.split_text(content)

            for idx, chunk in enumerate(chunks):
                chunk_metadata = metadata.copy()
                chunk_metadata["chunk_index"] = idx
                chunk_metadata["total_chunks"] = len(chunks)

                chunked_documents.append({
                    "content": chunk,
                    "metadata": chunk_metadata
                })

        return chunked_documents

    @staticmethod
    def split_by_verses(text: str, verses_per_chunk: int = 5) -> List[str]:
        """
        Split un texte biblique par versets

        Args:
            text: Texte contenant des versets
            verses_per_chunk: Nombre de versets par chunk

        Returns:
            List[str]: Liste de chunks
        """
        # Pattern pour détecter les numéros de versets (ex: "1. " ou "1 ")
        verse_pattern = r'\d+[.\s]+'

        # Trouver tous les versets
        verses = re.split(verse_pattern, text)
        verses = [v.strip() for v in verses if v.strip()]

        # Grouper par nombre de versets
        chunks = []
        for i in range(0, len(verses), verses_per_chunk):
            chunk_verses = verses[i:i + verses_per_chunk]
            chunk = " ".join(chunk_verses)
            if chunk:
                chunks.append(chunk)

        return chunks
