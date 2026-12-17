from app.services.rag.pipeline import format_context
from app.services.rag.prompts import NO_ANSWER
from tests.conftest import DATA_DIR, FAKE_ANSWER


def test_empty_index_returns_no_answer(pipeline):
    out = pipeline.ask("Combien de jours de télétravail ?")
    assert out.answer == NO_ANSWER
    assert out.sources == []


def test_ingest_is_idempotent(pipeline):
    n = pipeline.ingest_path(DATA_DIR / "conges.md")
    count = pipeline.index.count()
    pipeline.ingest_path(DATA_DIR / "conges.md")
    assert n > 0
    assert pipeline.index.count() == count  # pas de doublons


def test_ask_returns_answer_and_numbered_sources(pipeline):
    pipeline.ingest_path(DATA_DIR / "politique_teletravail.md")
    out = pipeline.ask("Combien de jours de télétravail par semaine ?", k=2)
    assert out.answer == FAKE_ANSWER
    assert [s.index for s in out.sources] == [1, 2]
    assert all(s.source == "politique_teletravail.md" for s in out.sources)
    assert out.latency_ms >= 0


def test_threshold_blocks_irrelevant_chunks(pipeline):
    pipeline.ingest_path(DATA_DIR / "conges.md")
    pipeline.settings.min_relevance_score = 2.0  # impossible à atteindre (score max = 1)
    out = pipeline.ask("Quelle est la capitale du Japon ?")
    assert out.answer == NO_ANSWER
    assert out.sources == []


def test_context_is_numbered(pipeline):
    pipeline.ingest_path(DATA_DIR / "conges.md")
    ctx = format_context(pipeline.retrieve("congés", k=2))
    assert ctx.startswith("[1]") and "\n\n[2]" in ctx
    assert "source : conges.md" in ctx