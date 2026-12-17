"""Point d'entrée : crée l'application et branche les routes de chaque service."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (enregistre les tables auprès de Base)
from app.api.routes import auth, health, rag
from app.core.database import Base, engine
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Au démarrage : crée les tables qui n'existent pas encore
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="RAG Assistant (local)",
    description="Assistant documentaire RAG avec un LLM local (Ollama + Qwen).",
    version="0.2.0",
    lifespan=lifespan,
)

# CORS : autorise le frontend (autre port = autre "origine") à appeler l'API depuis le navigateur
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(rag.router)