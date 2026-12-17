# Image de base : Linux léger + Python 3.12
FROM python:3.12-slim

# Pas de fichiers .pyc, logs affichés immédiatement
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# 1) Dépendances d'abord : cette couche reste en cache tant que les requirements ne changent pas
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

# 2) Puis le code (change souvent -> seule cette partie est reconstruite)
COPY app ./app
COPY tests ./tests
COPY data ./data
COPY pyproject.toml ./

# 3) Utilisateur non-root : si l'application est compromise, l'attaquant n'est pas root
RUN useradd --create-home appuser && mkdir -p /app/storage && chown -R appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]