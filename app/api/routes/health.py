from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health(settings: Settings = Depends(get_settings)):
    return {"status": "ok", "llm_model": settings.llm_model, "embedding_model": settings.embedding_model}