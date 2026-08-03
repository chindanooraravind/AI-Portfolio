from pathlib import Path

#root directory
BASE_DIR=Path(__file__).resolve().parent.parent

#Data

DATA_DIR = BASE_DIR/"data"/"policies"

#vector store
FAISS_INDEX_DIR= BASE_DIR/"faiss_index"

#Models

EMBEDDING_MODEL="nomic-embed-text"
CHAT_MODEL="llama3.2"
CHAT_TEMP=0

#Chunk Size

CHUNK_SIZE=200
CHUNK_OVERLAP = 30

# SEARCH Type

SEARCH_TYPE="mmr"
RETRIEVER_K=3
RETRIEVER_FETCH_K=8