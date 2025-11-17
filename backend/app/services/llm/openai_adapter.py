"""
Adapter pour OpenAI API
"""
from typing import Dict, Any, AsyncIterator
import openai
from openai import AsyncOpenAI

from app.services.llm.base import (
    BaseLLMAdapter,
    CompletionRequest,
    CompletionResponse,
    EmbeddingRequest,
    EmbeddingResponse,
)


class OpenAIAdapter(BaseLLMAdapter):
    """Adapter pour l'API OpenAI"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.model = config.get("model", "gpt-4")
        self.embedding_model = config.get("embedding_model", "text-embedding-3-small")

        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        self.client = AsyncOpenAI(api_key=self.api_key)

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Génère une completion avec OpenAI"""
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
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            },
            finish_reason=response.choices[0].finish_reason,
        )

    async def embed(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """Génère des embeddings avec OpenAI"""
        model = request.model or self.embedding_model

        response = await self.client.embeddings.create(
            model=model,
            input=request.texts,
        )

        embeddings = [item.embedding for item in response.data]

        return EmbeddingResponse(
            embeddings=embeddings,
            model=response.model,
            usage={"total_tokens": response.usage.total_tokens},
        )

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """Génère une completion en streaming avec OpenAI"""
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
