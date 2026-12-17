"""Chargement et découpage des documents (PDF, TXT, Markdown)."""
import hashlib
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def load_file(path: Path) -> list[Document]:
    """Un fichier -> une liste de Document (un par page pour un PDF)."""
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Format non supporté : {ext}")

    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        docs = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():  # on ignore les pages vides (ex. pages scannées sans texte)
                docs.append(Document(page_content=text, metadata={"source": path.name, "page": i + 1}))
        return docs

    text = path.read_text(encoding="utf-8", errors="ignore")
    return [Document(page_content=text, metadata={"source": path.name, "page": 1})]


def load_directory(directory: Path) -> list[Document]:
    """Charge tous les fichiers supportés d'un dossier (et de ses sous-dossiers)."""
    docs: list[Document] = []
    for path in sorted(directory.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            docs.extend(load_file(path))
    return docs


def split_documents(docs: list[Document], chunk_size: int, chunk_overlap: int) -> list[Document]:
    """Découpe en chunks et donne à chacun un identifiant stable."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        # On essaie de couper d'abord aux titres, puis aux paragraphes, puis aux phrases...
        separators=["\n## ", "\n### ", "\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    for i, chunk in enumerate(chunks):
        # Même propriétaire + même source + même page + même texte => même identifiant
        # (pas de doublons à la ré-ingestion, et deux utilisateurs avec le même fichier ne s'écrasent pas)
        
        m = chunk.metadata
        digest = hashlib.sha256(
            f"{m.get('owner_id')}|{m.get('source')}|{m.get('page')}|{chunk.page_content}".encode()
        ).hexdigest()[:16]
        chunk.metadata["chunk_id"] = digest
        chunk.metadata["chunk_index"] = i
    return chunks