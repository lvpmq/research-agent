from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    # Whole conversation. add_messages APPENDS new messages instead of
    # overwriting, which is what gives us multi-turn memory.
    messages: Annotated[list, add_messages]
    # The current question, as plain text
    question: str
    # Sub-questions produced by the planner
    plan: list[str]
    # Everything the tools found: title, url, snippet
    results: list[dict]
    # How many research rounds we've done (prevents infinite loops)
    attempts: int
    # Final answer's sources, shown to the user
    sources: list[str]