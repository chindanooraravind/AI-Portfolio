from langchain_ollama import ChatOllama
from config import CHAT_MODEL,CHAT_TEMP

def get_llm():
    return ChatOllama(model=CHAT_MODEL, temperature=CHAT_TEMP)



