"""Contrats d'entrée/sortie du service RAG (affichés dans Swagger)."""
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000,
                          examples=["Combien de jours de congés peut-on reporter ?"])
    top_k: int | None = Field(default=None, ge=1, le=20)


class SourceOut(BaseModel):
    index: int
    source: str
    page: int | None
    score: float
    excerpt: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceOut]
    latency_ms: float


class IngestResponse(BaseModel):
    filename: str
    chunks_indexed: int


class DocumentOut(BaseModel):
    source: str
    chunks: int