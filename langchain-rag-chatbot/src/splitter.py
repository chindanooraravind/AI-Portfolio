from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_OVERLAP,CHUNK_SIZE
# Split

def get_splitter():
    splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
    )
    return splitter