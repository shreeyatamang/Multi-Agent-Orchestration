from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

from app.llm import get_llm
from app.tools import search

PROMPT = (
    "You are a researcher. Use the search tool to find facts. "
    "Reply with a short bullet list of what you found."
)

tools = [search]
llm = get_llm().bind_tools(tools)


def researcher_node(state: MessagesState):
    messages = [SystemMessage(PROMPT)] + state["messages"]
    return {"messages": [llm.invoke(messages)]}


builder = StateGraph(MessagesState)
builder.add_node("researcher", researcher_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "researcher")
builder.add_conditional_edges("researcher", tools_condition)
builder.add_edge("tools", "researcher")

researcher = builder.compile()