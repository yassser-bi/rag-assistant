from tests.conftest import DATA_DIR


def upload(client, name):
    path = DATA_DIR / name
    return client.post("/rag/ingest", files={"file": (name, path.read_bytes(), "text/markdown")})


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ingest_list_and_ask(client):
    assert client.get("/rag/documents").json() == []

    r = upload(client, "conges.md")
    assert r.status_code == 200
    assert r.json()["filename"] == "conges.md" and r.json()["chunks_indexed"] > 0

    docs = client.get("/rag/documents").json()
    assert [d["source"] for d in docs] == ["conges.md"]

    r = client.post("/rag/ask", json={"question": "Combien de jours peut-on reporter ?"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"] and body["sources"]
    assert body["sources"][0]["source"] == "conges.md"


def test_reject_bad_format(client):
    r = client.post("/rag/ingest", files={"file": ("photo.png", b"x", "image/png")})
    assert r.status_code == 415


def test_reject_too_large_file(client, settings):
    settings.max_upload_mb = 0
    assert upload(client, "conges.md").status_code == 413


def test_question_too_short(client):
    assert client.post("/rag/ask", json={"question": "a"}).status_code == 422


def test_api_key(client, settings):
    settings.api_key = "secret"
    assert client.post("/rag/ask", json={"question": "télétravail ?"}).status_code == 401
    ok = client.post("/rag/ask", json={"question": "télétravail ?"}, headers={"X-API-Key": "secret"})
    assert ok.status_code == 200
    assert client.get("/health").status_code == 200  # /health reste public