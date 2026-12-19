from langgraph.types import Command
from app.supervisor import graph

thread_id = input("Task ID (use a NEW one for each task): ")
task = input("What should I research? ")
config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 25}

result = graph.invoke({"messages": [("user", task)]}, config)

while "__interrupt__" in result:
    print(result["__interrupt__"][0].value["report"])
    answer = input("\nType 'approve', or type feedback to rewrite: ").strip()
    result = graph.invoke(Command(resume=answer), config)

print("Done.")