"""Pipeline RAG : retrieve -> contexte numéroté -> génération avec citations."""
import time
from dataclasses import dataclass, field
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser

from app.core.config import Settings
from app.services.rag.ingestion import load_directory, load_file, split_documents
from app.services.rag.prompts import NO_ANSWER, RAG_PROMPT
from app.services.llm import get_chat_model, get_embeddings
from app.services.rag.vectorstore import VectorIndex


@dataclass
class Source:
    index: int
    source: str
    page: int | None
    score: float
    excerpt: str


@dataclass
class RAGAnswer:
    answer: str
    sources: list[Source] = field(default_factory=list)
    latency_ms: float = 0.0


def format_context(results: list[tuple[Document, float]]) -> str:
    """Numérote les extraits [1], [2]... pour que le LLM puisse les citer."""
    blocks = []
    for i, (doc, _) in enumerate(results, start=1):
        src, page = doc.metadata.get("source", "inconnu"), doc.metadata.get("page")
        blocks.append(f"[{i}] (source : {src}, page {page})\n{doc.page_content.strip()}")
    return "\n\n".join(blocks)


class RAGPipeline:
    def __init__(self, settings: Settings, llm: BaseChatModel | None = None, index: VectorIndex | None = None):
        self.settings = settings
        # llm et index sont optionnels : les tests (étape 7) pourront injecter des versions factices
        self.llm = llm or get_chat_model(settings)
        self.index = index or VectorIndex(settings, get_embeddings(settings))
        self.chain = RAG_PROMPT | self.llm | StrOutputParser()

    def ingest_path(self, path: Path, owner_id: int) -> int:
        docs = load_directory(path) if path.is_dir() else load_file(path)
        for doc in docs:
            doc.metadata["owner_id"] = owner_id  # chaque page "sait" à qui elle appartient
        chunks = split_documents(docs, self.settings.chunk_size, self.settings.chunk_overlap)
        return self.index.add(chunks)


    def retrieve(self, question: str, owner_id: int, k: int | None = None) -> list[tuple[Document, float]]:
        results = self.index.search(question, k or self.settings.top_k, owner_id)
        return [(doc, score) for doc, score in results if score >= self.settings.min_relevance_score]


    def ask(self, question: str, owner_id: int, k: int | None = None) -> RAGAnswer:
        start = time.perf_counter()
        results = self.retrieve(question, owner_id, k)
        if not results:
            # Aucun extrait assez pertinent : on ne dérange même pas le LLM
            return RAGAnswer(answer=NO_ANSWER, latency_ms=(time.perf_counter() - start) * 1000)

        answer = self.chain.invoke({"context": format_context(results), "question": question})
        sources = [
            Source(
                index=i,
                source=doc.metadata.get("source", "inconnu"),
                page=doc.metadata.get("page"),
                score=round(score, 4),
                excerpt=doc.page_content[:300],
            )
            for i, (doc, score) in enumerate(results, start=1)
        ]
        return RAGAnswer(answer=answer, sources=sources, latency_ms=(time.perf_counter() - start) * 1000)