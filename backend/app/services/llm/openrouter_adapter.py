"""
Adapter pour OpenRouter API (compatible OpenAI)
"""
from typing import Dict, Any, AsyncIterator
from openai import AsyncOpenAI

from app.services.llm.base import (
    BaseLLMAdapter,
    CompletionRequest,
    CompletionResponse,
    EmbeddingRequest,
    EmbeddingResponse,
)


class OpenRouterAdapter(BaseLLMAdapter):
    """Adapter pour l'API OpenRouter (utilise le format OpenAI)"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.model = config.get("model", "openai/gpt-4-turbo")
        self.base_url = config.get("base_url", "https://openrouter.ai/api/v1")
        self.embedding_model = config.get("embedding_model", "openai/text-embedding-3-small")

        if not self.api_key:
            raise ValueError("OpenRouter API key is required")

        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Génère une completion avec OpenRouter"""
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream=False,
        )

        return CompletionResponse(
            content=response.choices[0].message.content,
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                "total_tokens": response.usage.total_tokens if response.usage else 0,
            },
            finish_reason=response.choices[0].finish_reason,
        )

    async def embed(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """Génère des embeddings avec OpenRouter"""
        model = request.model or self.embedding_model

        response = await self.client.embeddings.create(
            model=model,
            input=request.texts,
        )

        embeddings = [item.embedding for item in response.data]

        return EmbeddingResponse(
            embeddings=embeddings,
            model=response.model,
            usage={"total_tokens": response.usage.total_tokens if response.usage else 0},
        )

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """Génère une completion en streaming avec OpenRouter"""
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
