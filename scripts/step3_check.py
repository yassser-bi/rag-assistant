from pathlib import Path

from app.services.rag.ingestion import load_directory, split_documents

docs = load_directory(Path("data/sample"))
print(f"{len(docs)} documents chargés")

chunks = split_documents(docs, chunk_size=300, chunk_overlap=30)
print(f"{len(chunks)} chunks\n")
for c in chunks:
    m = c.metadata
    print(f"[{m['chunk_id']}] {m['source']} p.{m['page']} ({len(c.page_content)} caractères)")
    print("    " + c.page_content[:90].replace("\n", " ") + "…")

# Idempotence : relancer le découpage donne exactement les mêmes identifiants
again = split_documents(load_directory(Path("data/sample")), chunk_size=300, chunk_overlap=30)
same = [c.metadata["chunk_id"] for c in chunks] == [c.metadata["chunk_id"] for c in again]
print("\nMêmes identifiants au 2e passage :", same)