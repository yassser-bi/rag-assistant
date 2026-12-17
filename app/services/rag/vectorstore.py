"""Base vectorielle : stockage des chunks et recherche par similarité (ChromaDB)."""
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from app.core.config import Settings


class VectorIndex:
    def __init__(self, settings: Settings, embeddings: Embeddings):
        self.store = Chroma(
            collection_name=settings.collection_name,
            embedding_function=embeddings,           # utilisé pour vectoriser chunks ET questions
            persist_directory=settings.persist_dir,  # la base est sauvegardée sur disque
            collection_metadata={"hnsw:space": "cosine"},  # distance cosinus, comme à l'étape 1
        )

    def count(self) -> int:
        return self.store._collection.count()

    def add(self, chunks: list[Document]) -> int:
        if not chunks:
            return 0
        # Dédoublonnage dans le lot, puis insertion avec nos identifiants stables :
        # un identifiant déjà présent est remplacé, pas dupliqué.
        unique = {c.metadata["chunk_id"]: c for c in chunks}
        self.store.add_documents(list(unique.values()), ids=list(unique.keys()))
        return len(unique)

    def search(self, query: str, k: int, owner_id: int) -> list[tuple[Document, float]]:
        """Les k chunks les plus proches, PARMI ceux de cet utilisateur uniquement."""
        return self.store.similarity_search_with_relevance_scores(query, k=k, filter={"owner_id": owner_id})

    def list_sources(self, owner_id: int) -> dict[str, int]:
        """{nom du document: nombre de chunks} pour cet utilisateur uniquement."""
        counts: dict[str, int] = {}
        for meta in self.store.get(where={"owner_id": owner_id}, include=["metadatas"])["metadatas"]:
            src = (meta or {}).get("source", "inconnu")
            counts[src] = counts.get(src, 0) + 1
        return dict(sorted(counts.items()))