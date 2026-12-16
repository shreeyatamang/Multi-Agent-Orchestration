from typing import Literal
from pydantic import BaseModel
from langchain_core.messages import SystemMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END

from app.llm import get_llm
from app.researcher import researcher
from app.writer import writer

PROMPT = (
    "You are a supervisor managing a researcher and a writer.\n"
    "- If no message starts with [RESEARCHER NOTES], pick 'researcher'.\n"
    "- If there are researcher notes but no message starting with [FINAL REPORT], pick 'writer'.\n"
    "- If a [FINAL REPORT] message exists, pick 'FINISH'.\n"
    "Researcher notes are NOT a report."
)


class State(MessagesState):
    next: str


class Decision(BaseModel):
    next: Literal["researcher", "writer", "FINISH"]


llm = get_llm().with_structured_output(Decision)


def supervisor_node(state: State):
    messages = [SystemMessage(PROMPT)] + state["messages"]
    decision = llm.invoke(messages)
    return {"next": decision.next}


def run_researcher(state: State):
    result = researcher.invoke({"messages": state["messages"]})
    text = result["messages"][-1].content
    return {"messages": [AIMessage(f"[RESEARCHER NOTES]\n{text}")]}


def run_writer(state: State):
    result = writer.invoke({"messages": state["messages"]})
    text = result["messages"][-1].content
    return {"messages": [AIMessage(f"[FINAL REPORT]\n{text}")]}


def route(state: State):
    return END if state["next"] == "FINISH" else state["next"]


builder = StateGraph(State)
builder.add_node("supervisor", supervisor_node)
builder.add_node("researcher", run_researcher)
builder.add_node("writer", run_writer)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route)
builder.add_edge("researcher", "supervisor")
builder.add_edge("writer", "supervisor")

graph = builder.compile()