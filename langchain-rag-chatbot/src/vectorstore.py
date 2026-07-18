from config import FAISS_INDEX_DIR
from langchain_community.vectorstores import FAISS

def create_vectorstore(chunks,embeedings):
    vectorstore=FAISS.from_documents(chunks,embeedings)
    vectorstore.save_local(str(FAISS_INDEX_DIR))
    return vectorstore

def load_vectorstore(embeedings):
    return FAISS.load_local(str(FAISS_INDEX_DIR),
                            embeedings,
                            allow_dangerous_deserialization=True)
