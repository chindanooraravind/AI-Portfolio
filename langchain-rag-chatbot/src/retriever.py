
from config import SEARCH_TYPE,RETRIEVER_K,RETRIEVER_FETCH_K

def get_retriever(vectorstore):
    return vectorstore.as_retriever(search_type=SEARCH_TYPE,search_kwargs={"k":RETRIEVER_K,"fetch_k":RETRIEVER_FETCH_K}) 
