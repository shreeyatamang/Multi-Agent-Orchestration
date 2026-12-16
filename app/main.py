from app.supervisor import graph

task = input("What should I research? ")
result = graph.invoke({"messages": [("user", task)]}, {"recursion_limit": 12})

print(result["messages"][-1].content)