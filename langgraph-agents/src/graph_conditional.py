from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import add_messages,StateGraph,START,END
from langchain_core.messages import HumanMessage,AIMessage,SystemMessage

from langchain_ollama import ChatOllama


class State(TypedDict):
    messages:Annotated[list,add_messages]
    question_type:str

llm=ChatOllama(model="llama3.2", temperature=0)

def classify_node(state:State)-> dict:
    """Node 1 --- classifies the question type"""
    print("----  Node1: Classify -----")
    last_message=state["messages"][-1].content.lower()

    if any(word in last_message for word in ["status","12345","67890","11111"]):
        question_type="status"
    else:
        question_type="policy"
    print(f"---Classified as {question_type} -------")
    return {"question_type": question_type}

def claim_status_node(state:State)-> dict:
    """ Node 2a - handles claim status questions"""
    print("--- Node 2a: Claim status ---")
    mock_data = {
        "12345":"Under Investigation - proviosional credit issued Jun 25",
        "67890":"Resolved - Approved. Final credit posted Jul 10",
        "11111": "Pending Review - Awaiting customer documents",
    }
    last_message =state["messages"][-1].content
    status="Claim not found"
    for claim_id,claim_status in mock_data.items():
        if claim_id in last_message:
            status=claim_status
            break

    return {
        "messages":[AIMessage(content=f"Claim status Result {status}")]   
    }


def policy_node(state:State) -> dict:
    """Node 2b - handles policy questions"""
    print("--- Node 2b: Policy ----")
    return {
        "messages":[AIMessage(content="Policy Info: Fraud Claims must be reported within 60 days. Porvisional credit issued within 10 business days under REGE.")]

    }

def respond_node(state:State) -> dict:
    """Node 3 - generates final response using LLM"""
    print("--- Node 3: Respond ---")
    messages_with_system =[
        SystemMessage(content="Answer only using the information provided in the conversation. Do no add anything from your own knowledge."),
        *state["messages"]
    ]
    response=llm.invoke(messages_with_system)
    return {"messages":[response]}

def route_question(state:State) -> str:
    """Reads state and return the next node name"""
    if state["question_type"]=="status":
        return "claim_status_node"
    else:
        return "policy_node"

builder = StateGraph(State)

# Register Nodes

builder.add_node("classify",classify_node)
builder.add_node("claim_status_node",claim_status_node)
builder.add_node("policy_node",policy_node)
builder.add_node("respond",respond_node)

# Fixed edges

builder.add_edge(START,"classify")
builder.add_edge("claim_status_node","respond")
builder.add_edge("policy_node","respond")
builder.add_edge("respond",END)

builder.add_conditional_edges("classify",route_question)

graph = builder.compile()


if __name__ == "__main__":
    print("\n === Test 1: status question ===")
    result=graph.invoke({
        "messages":[HumanMessage(content="what is the status of claim 12345")],
        "question_type":""
    })
    for msg in result["messages"]:
        print(f"[{msg.type}]:{msg.content}")

    # Test 2 -- policy question
    print("\n ==== Test 2 : policy question ===")
    result=graph.invoke({
        "messages":[HumanMessage(content="what is the fraud claim policy")],
        "question_type":""
    })

    for msg in result["messages"]:
        print(f"[{msg.type}]:{msg.content}")

