from config import CHAT_MODEL,CHAT_TEMP
from langchain_core.prompts import ChatMessagePromptTemplate,ChatPromptTemplate,MessagesPlaceholder

AGENT_SYSTEM_PROMPT = """ You are a debit card claims assistant. Follow these rules strictly:
    1. If the user mentions a claim ID (any number like 12345), ALWAYS call get_claim_status first.
    2. If the user asks about policies, rules or timelines, call search_policy.
    3. If the question involves both a claim ID and policy, call BOTH tools before answering.
    4. Never answer from your own knowledge - always use the tools."""

def get_rag_prompt():
    # -- prompt with chat history
    return ChatPromptTemplate.from_messages([
    ("system", """You are a helpful assistant. 
        Answer using only the context below. 
        If the answer is not in the context, say 'I don't know'.
    Context:
    {context}"""),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}"),
    ])
    