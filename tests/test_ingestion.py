import pytest

from app.services.rag.ingestion import load_file, split_documents
from tests.conftest import DATA_DIR


def test_load_markdown_keeps_source_and_page():
    docs = load_file(DATA_DIR / "conges.md")
    assert len(docs) == 1
    assert docs[0].metadata == {"source": "conges.md", "page": 1}
    assert "cinq jours" in docs[0].page_content


def test_unsupported_format_is_rejected(tmp_path):
    bad = tmp_path / "image.png"
    bad.write_bytes(b"x")
    with pytest.raises(ValueError):
        load_file(bad)


def test_split_respects_size_and_adds_ids():
    chunks = split_documents(load_file(DATA_DIR / "conges.md"), chunk_size=300, chunk_overlap=30)
    assert len(chunks) > 1
    assert all(len(c.page_content) <= 300 for c in chunks)
    assert all(len(c.metadata["chunk_id"]) == 16 for c in chunks)


def test_chunk_ids_are_stable():
    docs = load_file(DATA_DIR / "conges.md")
    first = [c.metadata["chunk_id"] for c in split_documents(docs, 300, 30)]
    second = [c.metadata["chunk_id"] for c in split_documents(docs, 300, 30)]
    assert first == second


def test_changed_text_gets_new_id(tmp_path):
    f = tmp_path / "note.md"
    f.write_text("Version 1 du texte.")
    id_v1 = split_documents(load_file(f), 300, 30)[0].metadata["chunk_id"]
    f.write_text("Version 2 du texte.")
    id_v2 = split_documents(load_file(f), 300, 30)[0].metadata["chunk_id"]
    assert id_v1 != id_v2