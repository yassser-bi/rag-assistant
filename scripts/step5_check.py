from pathlib import Path

from app.core.config import get_settings
from app.services.rag.pipeline import RAGPipeline

rag = RAGPipeline(get_settings())
print("Chunks indexés :", rag.ingest_path(Path("data/sample")))

questions = [
    "Combien de jours de congés peut-on reporter, et jusqu'à quand ?",
    "Quel matériel l'entreprise fournit-elle aux télétravailleurs ?",
    "Que signifie RAG ?",
    "Quelle est la capitale du Japon ?",
]
for q in questions:
    r = rag.ask(q)
    print(f"\nQ : {q}\nR : {r.answer}  ({r.latency_ms:.0f} ms)")
    for s in r.sources:
        print(f"    [{s.index}] {s.source} p.{s.page}  score {s.score}")