"""Étape 9.2 : créer la table users, puis écrire et relire une ligne."""
from sqlalchemy import inspect, select

from app import models  # noqa: F401  (enregistre la table users)
from app.core.database import Base, SessionLocal, engine
from app.models.user import User

# 1) Créer les tables qui n'existent pas encore
Base.metadata.create_all(bind=engine)

inspector = inspect(engine)
print("Tables :", inspector.get_table_names())
for col in inspector.get_columns("users"):
    print(f"  {col['name']:<16} {str(col['type']):<26} nullable={col['nullable']}")

# 2) Insérer, relire, puis supprimer un utilisateur de test
with SessionLocal() as db:
    user = User(email="test@example.com", full_name="Test", hashed_password="pas-encore-hache")
    db.add(user)
    db.commit()
    db.refresh(user)  # recharge les valeurs calculées par PostgreSQL (id, created_at)
    print(f"\nCréé : id={user.id}  email={user.email}  actif={user.is_active}  créé le={user.created_at}")

    found = db.scalar(select(User).where(User.email == "test@example.com"))
    print("Relu :", found.email)

    db.delete(found)
    db.commit()
    print("Supprimé.")