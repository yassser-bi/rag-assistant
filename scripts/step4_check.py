from pathlib import Path

from app.core.config import get_settings
from app.services.rag.ingestion import load_directory, split_documents
from app.services.llm import get_embeddings
from app.services.rag.vectorstore import VectorIndex

settings = get_settings()
index = VectorIndex(settings, get_embeddings(settings))
print("Chunks déjà en base :", index.count())

chunks = split_documents(load_directory(Path("data/sample")), settings.chunk_size, settings.chunk_overlap)
index.add(chunks)
print("Chunks en base après ajout :", index.count())

questions = [
    "Combien de jours de congés peut-on reporter ?",
    "Quel matériel fournit l'entreprise pour le télétravail ?",
    "Comment calculer la moyenne pondérée des notes ?",
]
for q in questions:
    print(f"\nQ : {q}")
    for doc, score in index.search(q, k=3):
        extrait = doc.page_content[:70].replace("\n", " ")
        print(f"  {score:.3f}  {doc.metadata['source']} p.{doc.metadata['page']} | {extrait}…")