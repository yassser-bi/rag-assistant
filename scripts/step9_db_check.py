"""Étape 9.1 : vérifier que Python se connecte à PostgreSQL."""
from sqlalchemy import create_engine, text

from app.core.config import get_settings

settings = get_settings()
engine = create_engine(settings.database_url)

with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar()
    database = conn.execute(text("SELECT current_database()")).scalar()

print("Connecté à :", database)
print(version)