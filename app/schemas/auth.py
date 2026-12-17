"""Contrats d'entrée/sortie du service d'authentification."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class UserOut(BaseModel):
    """Ce qu'on renvoie au client : jamais le mot de passe, même haché."""
    model_config = ConfigDict(from_attributes=True)  # permet de construire depuis un objet SQLAlchemy

    id: int
    email: EmailStr
    full_name: str | None
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"