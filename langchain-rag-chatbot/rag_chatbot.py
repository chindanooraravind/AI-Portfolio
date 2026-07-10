from langgraph.prebuilt import create_react_agent
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate,MessagesPlaceholder
from langchain_core.messages import HumanMessage,AIMessage,ToolMessage,SystemMessage
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.tools import tool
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
llm = ChatOllama(model="llama3.2", temperature=0)

# Tool definition and calling it
@tool
def get_claim_status(claim_id: str) -> str:
    """ALWAYS use this tool when a claim ID or claim number is mentioned 
    in the question. Extract the claim ID and call this tool first before 
    any other tool. A claim ID is a numeric value like 12345, 67890 etc."""
    mock_data = {
        "12345": "Under Investigation — Provisional credit issued on Jun 25",
        "67890": "Resolved — Approved. Final credit posted on Jul 01",
        "11111": "Pending Review — Awaiting customer documents",
        "99999": "Resolved — Denied. Transaction verified as authorized",
    }
    return mock_data.get(claim_id,f"claim id {claim_id} not found in system")
@tool
def get_customer_claims(customer_id: str) -> str:
    """Get all claims associated with a customer ID.
    Use this when user asks to list or view all claims for a customer."""
    mock_data = {
        "CUST001": ["12345 - Fraud - Under Investigation",
                    "67890 - Dispute - Resolved"],
        "CUST002": ["11111 - ATM - Pending Review"],
    }
    claims=mock_data.get(customer_id,[])
    if not claims:
        return f"No Claims found for customer {customer_id}"
    return f"claims for {customer_id}:\n"+ "\n".join(claims)

@tool
def search_policy(query:str) -> str:
    """Search policy documents for rules, timelines, and procedures.
    Use this for general policy questions, NOT for specific claim status. """
    docs=retriever.invoke(query)
    return format_docs(docs)

tools =[get_claim_status,get_customer_claims,search_policy]
# Binding tools to LLM
llm_with_tools = llm.bind_tools(tools)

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


system_prompt = """ You are a debit card claims assistant. Follow these rules strictly:
1. If the user mentions a claim ID (any number like 12345), ALWAYS call get_claim_status first.
2. If the user asks about policies, rules or timelines, call search_policy.
3. If the question involves both a claim ID and policy, call BOTH tools before answering.
4. Never answer from your own knowledge - always use the tools."""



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



agent = create_react_agent(model=llm,tools=tools,prompt=system_prompt)



# Simple RAG loop (NO RetrievalQA)
print("\nReAct Agent Ready(type 'exit' to quit)\n")
chat_history=[]

while True:
    query = input("Ask: ")
    if query.lower() in ["exit", "quit"]:
        break

    response= agent.invoke({
        "messages":[
            *chat_history,
            {"role":"user","content":query}
        ]
    })

    # for msg in response["messages"]:
    #     print(f"DEBUG [{msg.type}]: {str(msg.content)[:100]}")


      # Final answer is in the last message
    answer = response["messages"][-1].content
    print(f"\nAnswer: {answer}\n")

    # #step 1 : LLM decides - tool call or direct name ?
    # response=llm_with_tools.invoke([
    #     *chat_history,
    #     {"role":"user","content":query}
    # ])
    # step 2 : Did LLM call a tool?
    # if response.tool_calls:
    #     print(f"\n[Tool called: {response.tool_calls[0]['name']}]")

    #     #step 3: Execute the tool
    #     tool_call = response.tool_calls[0]
    #     tool_name = tool_call["name"]
    #     tool_args = tool_call["args"]

    #     # print(f"DEBUG tool_name from LLM: '{tool_name}'")
    #     # print(f"DEBUG all tools: {[(t.name, hasattr(t, 'name')) for t in tools]}")


    #     # step 3 - Find the right tool and run
    #     tool_map = {t.name: t for t in tools if hasattr(t, 'name')}
    #     # print(f"DEBUG tool_map keys: {list(tool_map.keys())}")
    #     tool_result = tool_map[tool_name].invoke(tool_args)

    #     # step 4 - pass result back to LLM for final answer

    #     final_response = llm_with_tools.invoke([
    #         *chat_history,
    #         {"role":"user","content":query},
    #         response,
    #         ToolMessage(content=tool_result, tool_call_id=tool_call["id"])
    #     ])
    #     answer=final_response.content
    # else:
    #     answer=chain.invoke({
    #         "question":query,
    #         "chat_history":chat_history
    #     })


    #udpate memory

    chat_history.append(HumanMessage(content=query))
    chat_history.append(AIMessage(content=answer))








    # #debug_chain(query)
    # response=chain.invoke({
    #     "question":query,
    #     "chat_history":chat_history
    # })
    # print(f"\nAnswer:{response}\n")

    # chat_history.append(HumanMessage(content=query))
    # chat_history.append(AIMessage(content=response))
    