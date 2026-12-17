"""Étape 1 : vérifier qu'on parle au LLM local et au modèle d'embeddings."""
import math

from langchain_ollama import ChatOllama, OllamaEmbeddings
OLLAMA_URL = "http://localhost:11434"
llm = ChatOllama(model="qwen2.5:3b", temperature=0)
emb = OllamaEmbeddings(model="nomic-embed-text:latest")

# 1) Le LLM génère du texte
print("LLM :", llm.invoke("En une phrase, qu'est-ce que le RAG ?").content)

# 2) Un embedding transforme un texte en une liste de nombres (un vecteur)
vecteur = emb.embed_query("Combien de jours de congés ?")
print(f"\nEmbedding : {len(vecteur)} nombres, début = {[round(x, 3) for x in vecteur[:5]]}")


# 3) Deux textes au sens proche donnent des vecteurs proches (similarité cosinus)
def cosinus(a, b):
    produit = sum(x * y for x, y in zip(a, b))
    return produit / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


question = emb.embed_query("Combien de jours de congés peut-on reporter ?")
phrases = [
    "Un maximum de cinq jours non pris peut être reporté sur l'année suivante.",
    "Le télétravail est limité à deux jours par semaine.",
    "La cantine ouvre à midi.",
]
print("\nSimilarité avec la question :")
for p in phrases:
    print(f"  {cosinus(question, emb.embed_query(p)):.3f}  {p}")