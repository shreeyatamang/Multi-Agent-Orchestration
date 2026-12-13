from app.agent import graph

result = graph.invoke({"messages": [("user", "What time is it right now?")]})

for msg in result["messages"]:
    print(type(msg).__name__, "->", msg.content)