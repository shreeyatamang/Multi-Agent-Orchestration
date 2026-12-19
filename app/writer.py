from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END

from app.llm import get_llm

PROMPT = (
    "You are a writer. Using the facts in the conversation, "
    "write a short report with a title and 2-3 short paragraphs. "
    "If a [HUMAN FEEDBACK] message exists, rewrite the report to follow it."
)
llm = get_llm()


def writer_node(state: MessagesState):
    messages = [SystemMessage(PROMPT)] + state["messages"]
    return {"messages": [llm.invoke(messages)]}


builder = StateGraph(MessagesState)
builder.add_node("writer", writer_node)
builder.add_edge(START, "writer")
builder.add_edge("writer", END)

writer = builder.compile()