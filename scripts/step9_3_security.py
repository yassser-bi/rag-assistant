"""Étape 9.3 : hachage des mots de passe et jetons JWT."""
import base64
import json

from app.core.config import get_settings
from app.services.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

settings = get_settings()

# --- 1) Mots de passe ---
h1 = hash_password("MotDePasse123")
h2 = hash_password("MotDePasse123")
print("Hash 1 :", h1)
print("Hash 2 :", h2)
print("Les deux hash sont identiques ?", h1 == h2)
print("Bon mot de passe accepté ?     ", verify_password("MotDePasse123", h1))
print("Mauvais mot de passe accepté ? ", verify_password("motdepasse123", h1))


# --- 2) Jeton JWT ---
def lire_partie(partie: str) -> dict:
    """Décode une partie du jeton (base64), SANS vérifier la signature."""
    return json.loads(base64.urlsafe_b64decode(partie + "=" * (-len(partie) % 4)))


token = create_access_token("42", settings)
entete, contenu, signature = token.split(".")
print("\nJeton :", token)
print("En-tête :", lire_partie(entete))
print("Contenu :", lire_partie(contenu))
print("Vérifié par l'API -> utilisateur :", decode_access_token(token, settings))

# --- 3) Tentatives de triche ---
faux_contenu = base64.urlsafe_b64encode(json.dumps({"sub": "1", "exp": 9999999999}).encode()).decode().rstrip("=")
jeton_modifie = f"{entete}.{faux_contenu}.{signature}"
print("\nJeton modifié (sub=1, sans re-signer) ->", decode_access_token(jeton_modifie, settings))

jeton_expire = create_access_token("42", settings.model_copy(update={"access_token_minutes": -1}))
print("Jeton expiré ->", decode_access_token(jeton_expire, settings))

autre_cle = settings.model_copy(update={"jwt_secret": "une-autre-cle-secrete-tout-aussi-longue-0123456789"})
print("Jeton vérifié avec une autre clé ->", decode_access_token(token, autre_cle))