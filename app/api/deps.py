"""Fournit aux endpoints les objets dont ils ont besoin."""
from functools import lru_cache

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.user import User
from app.services.auth.security import decode_access_token
from app.services.rag.pipeline import RAGPipeline

# Indique à FastAPI (et à Swagger) que le jeton s'obtient sur /auth/login
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@lru_cache
def get_rag_pipeline() -> RAGPipeline:
    # Créé au premier appel puis réutilisé : on ne recharge pas les modèles à chaque requête
    return RAGPipeline(get_settings())


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    """Lit le jeton de l'en-tête "Authorization: Bearer ..." et renvoie l'utilisateur connecté."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Jeton invalide ou expiré",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token, settings)
    if user_id is None:
        raise unauthorized
    user = db.get(User, int(user_id))
    if user is None or not user.is_active:
        raise unauthorized
    return user