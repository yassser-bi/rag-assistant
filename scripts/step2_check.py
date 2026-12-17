from app.core.config import get_settings
from app.services.llm import get_chat_model, get_embeddings

settings = get_settings()
print("Configuration :", settings.model_dump())

llm = get_chat_model(settings)
emb = get_embeddings(settings)

print("\nLLM :", llm.invoke("Dis bonjour en une phrase.").content)
print("Embedding :", len(emb.embed_query("test")), "nombres")