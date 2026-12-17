"""Connexion à PostgreSQL et sessions SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Classe mère de tous les modèles (tables)."""


# Le "moteur" gère un pool de connexions vers PostgreSQL
engine = create_engine(get_settings().database_url, pool_pre_ping=True)

# Fabrique de sessions : une session = une conversation avec la base
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    """Une session par requête, toujours fermée à la fin (même en cas d'erreur)."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()