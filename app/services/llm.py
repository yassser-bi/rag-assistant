"""Fabrique les modèles à partir de la configuration."""
from langchain_ollama import ChatOllama, OllamaEmbeddings

from app.core.config import Settings


def get_chat_model(settings: Settings) -> ChatOllama:
    return ChatOllama(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        base_url=settings.ollama_base_url,
    )


def get_embeddings(settings: Settings) -> OllamaEmbeddings:
    return OllamaEmbeddings(model=settings.embedding_model, base_url=settings.ollama_base_url)