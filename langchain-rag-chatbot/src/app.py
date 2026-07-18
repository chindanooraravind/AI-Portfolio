from loaders import load_documents
from splitter import get_splitter
from embeddings import get_embedding
from retriever import get_retriever
from llm import get_llm
from tools import create_tools
from prompts import get_rag_prompt,AGENT_SYSTEM_PROMPT
from vectorstore import create_vectorstore,load_vectorstore
from agent import create_agent


from config import DATA_DIR,FAISS_INDEX_DIR


embeddings = get_embedding()

if FAISS_INDEX_DIR.exists():
    vectorstore=load_vectorstore(embeddings)
else:
    docs=load_documents(str(DATA_DIR))
    print(f"Loaded documents: {len(docs)}")
    splitter = get_splitter()
    chunks = splitter.split_documents(docs)
    vectorstore=create_vectorstore(chunks,embeddings)

retriever = get_retriever(vectorstore)
llm = get_llm()
tools=create_tools(retriever)

prompt=get_rag_prompt()
agent=create_agent(llm,tools)

print("\nClaims Assistant Ready (type exit to quit)\n")

while True:

    query = input("Ask: ")

    if query.lower() in ["exit", "quit"]:
        break

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        }
    )

    print(
        "\nAnswer:",
        response["messages"][-1].content
    )





