from langchain_ollama import OllamaEmbeddings
from config import EMBEDDING_MODEL

# Embeddings
def get_embedding():
    return OllamaEmbeddings(model=EMBEDDING_MODEL)

