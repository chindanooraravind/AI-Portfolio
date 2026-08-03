from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage
from langchain_ollama import ChatOllama  # ← add this
from src.llm import get_llm

# # Define llm directly here for now
# llm = ChatOllama(model="llama3.2", temperature=0)  # ← add this

llm = get_llm()

class State(TypedDict):
    messages: Annotated[list,add_messages]
    user_name:str


def greet_node(state: State) -> dict:
    print("--- Node 1: Greet ---")
    #print(f"DEBUG messages count: {len(state['messages'])}")
    
    if not state["messages"]:
        content = "no message"
    else:
        last = state["messages"][-1]
        content = last.content if hasattr(last, 'content') else str(last)
    
    return {
        "messages": [AIMessage(content=f"Hello! You said: '{content}'. Let me process this.")]
    }

def process_node(state: State) -> dict:
    """Node 2 - processes the intput """
    print("--- Node 2 :process ------")
    return {
        "messages":[AIMessage(content="Processing your request through the claims system...")]
    }

def response_node(state:State) -> dict:
    """Node 3 -- generates the final response using LLM"""
    print("--- Node 3 : Respond -------")
    response = llm.invoke(state["messages"])
    return {"messages":[response]}

#Build Graph
builder = StateGraph(State)

#Register Nodes
builder.add_node("greet",greet_node)
builder.add_node("process",process_node)
builder.add_node("respond",response_node)

#connect nodes with edges
builder.add_edge(START,"greet")
builder.add_edge("greet","process")
builder.add_edge("process","respond")
builder.add_edge("respond",END)

# Compile - validates the graph structure and returns runnable
graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke({
        "messages": [HumanMessage(content="I have a problem with my debit card")],
        "user_name": "Avi"
    })

    print("\n== Final state messages ===")
    for msg in result["messages"]:
        print(f"[{msg.type}]:{msg.content}")



