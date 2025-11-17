"""
Tests pour les adapters LLM
"""
import pytest
from app.services.llm.base import Message, CompletionRequest, EmbeddingRequest
from app.services.llm.factory import get_llm_adapter


class TestLLMFactory:
    """Tests pour la factory LLM"""

    def test_get_openai_adapter(self):
        """Test création adapter OpenAI"""
        try:
            adapter = get_llm_adapter("openai")
            assert adapter is not None
        except ValueError as e:
            # API key manquante en environnement de test
            assert "api_key" in str(e).lower()

    def test_get_gemini_adapter(self):
        """Test création adapter Gemini"""
        try:
            adapter = get_llm_adapter("gemini")
            assert adapter is not None
        except ValueError as e:
            assert "api_key" in str(e).lower()

    def test_get_openrouter_adapter(self):
        """Test création adapter OpenRouter"""
        try:
            adapter = get_llm_adapter("openrouter")
            assert adapter is not None
        except ValueError as e:
            assert "api_key" in str(e).lower()

    def test_invalid_provider(self):
        """Test provider invalide"""
        with pytest.raises(ValueError):
            get_llm_adapter("invalid_provider")


class TestCompletionRequest:
    """Tests pour CompletionRequest"""

    def test_create_completion_request(self):
        """Test création d'une requête de completion"""
        messages = [
            Message(role="system", content="You are a helpful assistant"),
            Message(role="user", content="Hello")
        ]

        request = CompletionRequest(
            messages=messages,
            temperature=0.7,
            max_tokens=100
        )

        assert len(request.messages) == 2
        assert request.temperature == 0.7
        assert request.max_tokens == 100


class TestEmbeddingRequest:
    """Tests pour EmbeddingRequest"""

    def test_create_embedding_request(self):
        """Test création d'une requête d'embedding"""
        texts = ["Hello world", "Test embedding"]

        request = EmbeddingRequest(texts=texts)

        assert len(request.texts) == 2
        assert request.texts[0] == "Hello world"
