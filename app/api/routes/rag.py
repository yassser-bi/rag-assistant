"""Endpoints du service RAG : /rag/ingest, /rag/documents, /rag/ask.
Chaque utilisateur ne voit et n'interroge QUE ses propres documents."""
import logging
import tempfile
from dataclasses import asdict
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.deps import get_current_user, get_rag_pipeline
from app.core.config import Settings, get_settings
from app.models.user import User
from app.schemas.rag import AskRequest, AskResponse, DocumentOut, IngestResponse
from app.services.rag.ingestion import SUPPORTED_EXTENSIONS
from app.services.rag.pipeline import RAGPipeline

logger = logging.getLogger("rag")

# Toutes les routes de ce fichier commencent par /rag et exigent un utilisateur connecté
router = APIRouter(prefix="/rag", tags=["rag"], dependencies=[Depends(get_current_user)])


@router.post("/ingest", response_model=IngestResponse)
def ingest(
    file: UploadFile = File(...),
    pipeline: RAGPipeline = Depends(get_rag_pipeline),
    settings: Settings = Depends(get_settings),
    user: User = Depends(get_current_user),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=415, detail=f"Formats acceptés : {sorted(SUPPORTED_EXTENSIONS)}")
    content = file.file.read()
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Fichier trop volumineux")

    # On écrit le fichier dans un dossier temporaire, supprimé automatiquement après l'indexation
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / Path(file.filename).name
        path.write_bytes(content)
        n = pipeline.ingest_path(path, owner_id=user.id)

    if n == 0:
        # Aucun texte extrait : souvent un PDF scanné (pages en images, sans couche texte)
        raise HTTPException(
            status_code=422,
            detail="Aucun texte n'a pu être extrait de ce fichier (PDF scanné ?). Utilisez un PDF contenant du texte.",
        )
    logger.info("Ingestion %s par %s : %d chunks", file.filename, user.email, n)
    return IngestResponse(filename=file.filename, chunks_indexed=n)


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(
    pipeline: RAGPipeline = Depends(get_rag_pipeline),
    user: User = Depends(get_current_user),
):
    sources = pipeline.index.list_sources(owner_id=user.id)
    return [DocumentOut(source=s, chunks=n) for s, n in sources.items()]


@router.post("/ask", response_model=AskResponse)
def ask(
    req: AskRequest,
    pipeline: RAGPipeline = Depends(get_rag_pipeline),
    user: User = Depends(get_current_user),
):
    result = pipeline.ask(req.question, owner_id=user.id, k=req.top_k)
    logger.info("Question de %s traitée en %.0f ms (%d sources)", user.email, result.latency_ms, len(result.sources))
    return AskResponse(
        answer=result.answer,
        sources=[asdict(s) for s in result.sources],
        latency_ms=result.latency_ms,
    )