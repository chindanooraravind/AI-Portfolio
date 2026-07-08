One-Line Summary of the Full Flow
User question
  → retriever finds relevant chunks (MMR, k=3)
  → format_docs joins them as context
  → prompt fills template (context + history + question)
  → llama3 generates answer
  → StrOutputParser returns clean text
  → answer printed, question+answer appended to chat_history



—— Detailed summary below ———

- [ ] embeddings = OllamaEmbeddings(model="nomic-embed-text")

Loads the dedicated embedding model. This is used to convert text into vectors (arrays of numbers). Used in two places — when building the index and when searching it. Must be the same model both times.

—————
if os.path.exists("faiss_index"):
    vectorstore = FAISS.load_local("faiss_index", embeddings,
                   allow_dangerous_deserialization=True)
else:
    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local("faiss_index")
————————
Smart persistence logic — if index already exists on disk, load it (fast). If not, embed all chunks and build a new index, then save it. Avoids re-embedding every time you restart the chatbot.

———————————
Block 6 — Retriever

retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 3, "fetch_k": 8}
)
Wraps the vector store as a retriever. MMR (Maximal Marginal Relevance) fetches 8 candidates and returns the 3 most relevant and diverse results — avoids returning near-duplicate chunks. This is what runs when a user asks a question.
———————

Block 8 — Prompt Template

python
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful assistant.
Answer using only the context below.
If the answer is not in the context, say 'I don't know'.
Context: {context}"""),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{question}"),
])
Defines the structure of every message sent to the LLM. Three parts — system instruction (tells LLM to answer only from context), chat_history placeholder (injects previous conversation turns for memory), and human question. {context} and {question} get filled at runtime.

Block 9 — format_docs Helper

python
def format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)

Block 10 — LCEL Chain

python
chain = (
    RunnablePassthrough.assign(
        context=lambda x: format_docs(retriever.invoke(x["question"]))
    )
    | prompt
    | llm
    | StrOutputParser()
)
The core pipeline wired together with | (pipe operator). Executes left to right:
* RunnablePassthrough.assign — runs the retriever on the question, formats results, adds as context
* prompt — fills the template with context + chat_history + question
* llm — sends the filled prompt to Llama3, gets response
* StrOutputParser — extracts clean string from LLM response object

Block 11 — Chat Loop with Memory

python
chat_history = []

while True:
    query = input("Ask: ")
    if query.lower() in ["exit", "quit"]:
        break

    response = chain.invoke({
        "question": query,
        "chat_history": chat_history
    })

    print(f"\nAnswer: {response}\n")

    chat_history.append(HumanMessage(content=query))
    chat_history.append(AIMessage(content=response))
Runs the chatbot in a loop. chat_history starts empty and grows with each turn — both the human question and AI answer are appended as typed message objects. On the next question, the full history is passed into the prompt via MessagesPlaceholder, giving the LLM memory of the conversation.
