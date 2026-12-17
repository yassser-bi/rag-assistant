"""Fixtures partagées : une config de test, un pipeline factice et un client HTTP."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from app.api.deps import get_rag_pipeline
from app.core.config import Settings, get_settings
from app.main import app
from app.services.rag.pipeline import RAGPipeline
from app.services.rag.vectorstore import VectorIndex

DATA_DIR = Path(__file__).parent.parent / "data" / "sample"
FAKE_ANSWER = "Le télétravail est limité à deux jours par semaine [1]."


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        _env_file=None,                            # on ignore le .env : les tests ne dépendent pas de ta machine
        persist_dir=str(tmp_path / "storage"),     # une base Chroma neuve et jetable pour chaque test
        collection_name="test",
        chunk_size=300,
        chunk_overlap=30,
        min_relevance_score=-1.0,                  # les faux embeddings donnent des scores sans sens : on garde tout
        api_key=None,
    )


@pytest.fixture
def pipeline(settings) -> RAGPipeline:
    # Faux LLM (réponse fixe) + faux embeddings (vecteurs déterministes) : ni Ollama ni GPU nécessaires
    llm = FakeListChatModel(responses=[FAKE_ANSWER])
    index = VectorIndex(settings, DeterministicFakeEmbedding(size=64))
    return RAGPipeline(settings, llm=llm, index=index)


@pytest.fixture
def client(pipeline, settings):
    # On remplace les vraies dépendances de l'API par nos versions de test
    app.dependency_overrides[get_rag_pipeline] = lambda: pipeline
    app.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()