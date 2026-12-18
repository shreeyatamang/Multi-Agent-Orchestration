from app.supervisor import graph

thread_id = input("Task ID (reuse an old one to resume): ")
task = input("What should I research? ")

config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 12}
result = graph.invoke({"messages": [("user", task)]}, config)

print(result["messages"][-1].content)