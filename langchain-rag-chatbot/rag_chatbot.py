from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate,MessagesPlaceholder
from langchain_core.messages import HumanMessage,AIMessage
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import os

# Load docs
loader = DirectoryLoader("langchain-docs",glob="**/*_policy.txt")
docs = loader.load()

# ADD THIS DEBUG BLOCK:
# print(f"\nDEBUG: Total docs loaded: {len(docs)}")
# for i, doc in enumerate(docs):
#     print(f"Doc {i+1}: {doc.metadata}")
#     print(f"Content preview: {doc.page_content[:100]}")
#     print("---")

# Split
splitter = RecursiveCharacterTextSplitter(
    chunk_size=200,
    chunk_overlap=30
)
chunks = splitter.split_documents(docs)

# Embeddings
embeddings = OllamaEmbeddings(model="nomic-embed-text")

# --- FAISS:persist and Load

if os.path.exists("faiss_index"):
    print("Loading existing FAISS index .....")
    vectorstore = FAISS.load_local("faiss_index",embeddings,allow_dangerous_deserialization=True)
else:
    print("creating FAISS Index")
    vectorstore=FAISS.from_documents(chunks,embeddings)
    vectorstore.save_local("faiss_index")

#-- ------ Retriever (MMR)---
retriever = vectorstore.as_retriever(search_type='mmr',search_kwargs={"k":3,"fetch_K":8}) 


# LLM
llm = ChatOllama(model="llama3", temperature=0)

# -- prompt with chat history
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful assistant. 
Answer using only the context below. 
If the answer is not in the context, say 'I don't know'.

Context:
{context}"""),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{question}"),
])

def format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)

# --- LCEL Chain ---
chain = (
    RunnablePassthrough.assign(
        context=lambda x: format_docs(retriever.invoke(x["question"]))
    )
    | prompt
    | llm
    | StrOutputParser()
)

# Simple RAG loop (NO RetrievalQA)
print("\nRAG Chatbot Ready(type 'exit' to quit)\n")
chat_history=[]

# Replace your chain with this debug version temporarily:
def debug_chain(query):
    retrieved = retriever.invoke(query)
    print(f"\nDEBUG retrieved {len(retrieved)} chunks:")
    for i, doc in enumerate(retrieved):
        print(f"Chunk {i+1}: {doc.page_content[:80]}")
    
    context = format_docs(retrieved)
    print(f"\nDEBUG context passed to LLM:\n{context[:300]}")
    return context


while True:
    query = input("Ask: ")
    if query.lower() in ["exit", "quit"]:
        break
    #debug_chain(query)
    response=chain.invoke({
        "question":query,
        "chat_history":chat_history
    })
    print(f"\nAnswer:{response}\n")

    chat_history.append(HumanMessage(content=query))
    chat_history.append(AIMessage(content=response))
    