"""
Adapter pour Google Gemini API
"""
from typing import Dict, Any, AsyncIterator
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from app.services.llm.base import (
    BaseLLMAdapter,
    CompletionRequest,
    CompletionResponse,
    EmbeddingRequest,
    EmbeddingResponse,
)


class GeminiAdapter(BaseLLMAdapter):
    """Adapter pour l'API Google Gemini"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.model_name = config.get("model", "gemini-1.5-pro")
        self.embedding_model = config.get("embedding_model", "models/text-embedding-004")

        if not self.api_key:
            raise ValueError("Gemini API key is required")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

        # Configuration de sécurité permissive pour contenu religieux
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Génère une completion avec Gemini"""
        # Convertir les messages au format Gemini
        prompt = self._format_messages(request.messages)

        generation_config = genai.types.GenerationConfig(
            temperature=request.temperature,
            max_output_tokens=request.max_tokens,
        )

        response = await self.model.generate_content_async(
            prompt,
            generation_config=generation_config,
            safety_settings=self.safety_settings,
        )

        return CompletionResponse(
            content=response.text,
            model=self.model_name,
            usage={
                "prompt_tokens": response.usage_metadata.prompt_token_count,
                "completion_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": response.usage_metadata.total_token_count,
            },
            finish_reason=str(response.candidates[0].finish_reason) if response.candidates else None,
        )

    async def embed(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """Génère des embeddings avec Gemini"""
        embeddings = []

        for text in request.texts:
            result = genai.embed_content(
                model=self.embedding_model,
                content=text,
                task_type="retrieval_document",
            )
            embeddings.append(result["embedding"])

        return EmbeddingResponse(
            embeddings=embeddings,
            model=self.embedding_model,
            usage={"total_tokens": len(request.texts) * 10},  # Estimation
        )

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """Génère une completion en streaming avec Gemini"""
        prompt = self._format_messages(request.messages)

        generation_config = genai.types.GenerationConfig(
            temperature=request.temperature,
            max_output_tokens=request.max_tokens,
        )

        response = await self.model.generate_content_async(
            prompt,
            generation_config=generation_config,
            safety_settings=self.safety_settings,
            stream=True,
        )

        async for chunk in response:
            if chunk.text:
                yield chunk.text

    def _format_messages(self, messages) -> str:
        """Formate les messages pour Gemini (qui utilise un format plus simple)"""
        formatted = []
        for msg in messages:
            if msg.role == "system":
                formatted.append(f"[SYSTEM] {msg.content}")
            elif msg.role == "user":
                formatted.append(f"[USER] {msg.content}")
            elif msg.role == "assistant":
                formatted.append(f"[ASSISTANT] {msg.content}")

        return "\n\n".join(formatted)
