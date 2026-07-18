from prompts import AGENT_SYSTEM_PROMPT
from langgraph.prebuilt import create_react_agent

def create_agent(llm, tools):

    return create_react_agent(
        model=llm,
        tools=tools,
        prompt=AGENT_SYSTEM_PROMPT
    )