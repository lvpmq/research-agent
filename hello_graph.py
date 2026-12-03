from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# State: the shared "notebook" every node reads from and writes to
class State(TypedDict):
    topic: str
    plan: str

# Node: a plain function that receives the state and returns an update
def planner(state: State) -> dict:
    return {"plan": f"Research plan for: {state['topic']}"}

builder = StateGraph(State)
builder.add_node("planner", planner)
builder.add_edge(START, "planner")
builder.add_edge("planner", END)
graph = builder.compile()

print(graph.invoke({"topic": "solar energy"}))