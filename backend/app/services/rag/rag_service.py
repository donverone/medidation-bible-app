"""
Service RAG principal
"""
import uuid
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.services.llm.base import Message, CompletionRequest, EmbeddingRequest
from app.services.llm.factory import get_current_llm_adapter
from app.services.vector_db.base import Document, SearchResult
from app.services.vector_db.factory import get_current_vector_db_adapter
from app.services.ingestion.document_processor import DocumentProcessor
from app.services.ingestion.text_splitter import TextSplitter


class RAGService:
    """Service RAG pour la recherche et génération augmentée"""

    def __init__(self):
        self.text_splitter = TextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )

    async def ingest_file(
        self,
        file_path: str,
        collection_name: str = "bible_verses"
    ) -> Dict[str, Any]:
        """
        Ingère un fichier dans le vector store

        Args:
            file_path: Chemin du fichier
            collection_name: Nom de la collection

        Returns:
            Dict contenant les statistiques d'ingestion
        """
        # 1. Parser le fichier
        documents = await DocumentProcessor.process_file(file_path)

        # 2. Chunker les documents
        chunked_docs = self.text_splitter.split_documents(documents)

        # 3. Générer les embeddings
        llm_adapter = get_current_llm_adapter()
        texts = [doc["content"] for doc in chunked_docs]

        # Générer embeddings par batch de 100
        batch_size = 100
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            embedding_request = EmbeddingRequest(texts=batch_texts)
            embedding_response = await llm_adapter.embed(embedding_request)
            all_embeddings.extend(embedding_response.embeddings)

        # 4. Créer les documents avec embeddings
        vector_documents = []
        for idx, (doc, embedding) in enumerate(zip(chunked_docs, all_embeddings)):
            vector_doc = Document(
                id=str(uuid.uuid4()),
                content=doc["content"],
                metadata=doc["metadata"],
                embedding=embedding
            )
            vector_documents.append(vector_doc)

        # 5. Ajouter au vector store
        vector_db = await get_current_vector_db_adapter()
        document_ids = await vector_db.add_documents(
            documents=vector_documents,
            collection_name=collection_name
        )

        return {
            "success": True,
            "documents_processed": len(documents),
            "chunks_created": len(chunked_docs),
            "document_ids": document_ids[:10],  # Premiers 10 IDs
            "collection_name": collection_name
        }

    async def search(
        self,
        query: str,
        top_k: int = None,
        collection_name: str = "bible_verses",
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """
        Recherche des documents pertinents

        Args:
            query: Requête de recherche
            top_k: Nombre de résultats (par défaut depuis settings)
            collection_name: Nom de la collection
            filter_metadata: Filtres sur les métadonnées

        Returns:
            List[SearchResult]: Résultats de recherche
        """
        top_k = top_k or settings.TOP_K_RESULTS

        # 1. Générer l'embedding de la requête
        llm_adapter = get_current_llm_adapter()
        embedding_request = EmbeddingRequest(texts=[query])
        embedding_response = await llm_adapter.embed(embedding_request)
        query_embedding = embedding_response.embeddings[0]

        # 2. Rechercher dans le vector store
        vector_db = await get_current_vector_db_adapter()
        results = await vector_db.search(
            query_embedding=query_embedding,
            top_k=top_k,
            collection_name=collection_name,
            filter_metadata=filter_metadata
        )

        return results

    async def chat(
        self,
        query: str,
        collection_name: str = "bible_verses",
        conversation_history: Optional[List[Message]] = None,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Chat avec RAG - récupère des passages pertinents et génère une réponse

        Args:
            query: Question de l'utilisateur
            collection_name: Collection à utiliser
            conversation_history: Historique de conversation
            system_prompt: Prompt système personnalisé

        Returns:
            Dict avec la réponse et les sources
        """
        # 1. Rechercher les passages pertinents
        search_results = await self.search(
            query=query,
            collection_name=collection_name
        )

        # 2. Construire le contexte
        context_parts = []
        sources = []

        for idx, result in enumerate(search_results):
            doc = result.document
            context_parts.append(f"[Source {idx + 1}] {doc.content}")
            sources.append({
                "index": idx + 1,
                "content": doc.content,
                "metadata": doc.metadata,
                "score": result.score
            })

        context = "\n\n".join(context_parts)

        # 3. Construire le prompt système
        if system_prompt is None:
            system_prompt = f"""Tu es un assistant spirituel spécialisé dans la méditation de la Parole de DIEU (Bible).

Ton rôle est d'aider les utilisateurs à comprendre, méditer et appliquer les Écritures dans leur vie quotidienne.

Voici les passages bibliques pertinents pour répondre à la question :

{context}

Instructions :
- Base tes réponses UNIQUEMENT sur les passages fournis ci-dessus
- Cite les sources en utilisant [Source X]
- Sois respectueux, encourageant et édifiant
- Si tu ne trouves pas la réponse dans les passages, dis-le honnêtement
- Propose des pistes de réflexion et d'application pratique
"""

        # 4. Construire les messages
        messages = [Message(role="system", content=system_prompt)]

        # Ajouter l'historique de conversation si présent
        if conversation_history:
            messages.extend(conversation_history)

        # Ajouter la question actuelle
        messages.append(Message(role="user", content=query))

        # 5. Générer la réponse
        llm_adapter = get_current_llm_adapter()
        completion_request = CompletionRequest(
            messages=messages,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS
        )

        completion_response = await llm_adapter.complete(completion_request)

        return {
            "answer": completion_response.content,
            "sources": sources,
            "model": completion_response.model,
            "usage": completion_response.usage
        }

    async def stream_chat(
        self,
        query: str,
        collection_name: str = "bible_verses",
        conversation_history: Optional[List[Message]] = None,
        system_prompt: Optional[str] = None
    ):
        """
        Chat avec RAG en streaming

        Args:
            query: Question de l'utilisateur
            collection_name: Collection à utiliser
            conversation_history: Historique de conversation
            system_prompt: Prompt système personnalisé

        Yields:
            str: Chunks de réponse
        """
        # 1. Rechercher les passages pertinents
        search_results = await self.search(
            query=query,
            collection_name=collection_name
        )

        # 2. Construire le contexte
        context_parts = []
        for idx, result in enumerate(search_results):
            context_parts.append(f"[Source {idx + 1}] {result.document.content}")

        context = "\n\n".join(context_parts)

        # 3. Construire le prompt système
        if system_prompt is None:
            system_prompt = f"""Tu es un assistant spirituel spécialisé dans la méditation de la Parole de DIEU (Bible).

Voici les passages bibliques pertinents :

{context}

Base tes réponses sur ces passages et cite les sources avec [Source X].
"""

        # 4. Construire les messages
        messages = [Message(role="system", content=system_prompt)]

        if conversation_history:
            messages.extend(conversation_history)

        messages.append(Message(role="user", content=query))

        # 5. Stream la réponse
        llm_adapter = get_current_llm_adapter()
        completion_request = CompletionRequest(
            messages=messages,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
            stream=True
        )

        async for chunk in llm_adapter.stream_complete(completion_request):
            yield chunk

    async def get_collection_stats(self, collection_name: str = "bible_verses") -> Dict[str, Any]:
        """
        Récupère les statistiques d'une collection

        Args:
            collection_name: Nom de la collection

        Returns:
            Dict avec les statistiques
        """
        vector_db = await get_current_vector_db_adapter()
        return await vector_db.get_stats(collection_name)
