"""Configuration centralisée : lue depuis les variables d'environnement ou le fichier .env."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Ollama ---
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "qwen2.5:7b"
    llm_temperature: float = 0.0
    embedding_model: str = "bge-m3"

    # --- Base vectorielle ---
    persist_dir: str = "./storage"
    collection_name: str = "documents"

    # --- Découpage & recherche ---
    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 4
    min_relevance_score: float = 0.0   # chunks below this score are ignored
    
        # --- Sécurité API ---
    
    max_upload_mb: int = 20
        # --- Base de données relationnelle (utilisateurs) ---
    database_url: str = "postgresql+psycopg://rag:rag_password@localhost:5432/rag"
        # --- Authentification (JWT) ---
    jwt_secret: str = "dev-secret-a-remplacer-en-production-0123456789"  # à changer dans .env !
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
        # --- Frontend ---
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()