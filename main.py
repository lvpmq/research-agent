from langchain_core.messages import HumanMessage
from graph import build_graph

graph = build_graph()

# Same thread_id = same conversation. Change it to start a fresh one.
config = {"configurable": {"thread_id": "demo-1"}}

print("Research assistant ready. Type 'quit' to exit.\n")
while True:
    question = input("You: ").strip()
    if question.lower() in ("quit", "exit"):
        break
    if not question:
        continue
    result = graph.invoke(
        {"messages": [HumanMessage(content=question)], "question": question},
        config,
    )
    print("\nAgent:", result["messages"][-1].content, "\n")