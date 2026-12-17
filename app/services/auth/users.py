"""Opérations sur les utilisateurs."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import UserCreate
from app.services.auth.security import hash_password, password_hash, verify_password

# Hash factice : si l'email n'existe pas, on vérifie quand même un mot de passe,
# pour que la réponse prenne le même temps (sinon on pourrait deviner quels emails existent)
_DUMMY_HASH = hash_password("mot-de-passe-factice")


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def create_user(db: Session, data: UserCreate) -> User:
    user = User(email=data.email.lower(), full_name=data.full_name, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if user is None:
        password_hash.verify(password, _DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user