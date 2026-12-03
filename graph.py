import sqlite3
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from state import AgentState
from nodes import (planner, researcher, evaluator, responder, fallback,
                   route_after_evaluation)


def build_graph():
    builder = StateGraph(AgentState)

    # Nodes
    builder.add_node("planner", planner)
    builder.add_node("researcher", researcher)
    builder.add_node("evaluator", evaluator)
    builder.add_node("responder", responder)
    builder.add_node("fallback", fallback)

    # Fixed edges
    builder.add_edge(START, "planner")
    builder.add_edge("planner", "researcher")
    builder.add_edge("researcher", "evaluator")

    
    builder.add_conditional_edges(
        "evaluator",
        route_after_evaluation,
        ["responder", "researcher", "fallback"],
    )

    builder.add_edge("responder", END)
    builder.add_edge("fallback", END)

 
    conn = sqlite3.connect("memory.db", check_same_thread=False)
    return builder.compile(checkpointer=SqliteSaver(conn))