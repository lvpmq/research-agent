from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from state import AgentState

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


def get_text(message) -> str:
    """Gemini may return a list of blocks. This extracts just the plain text."""
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(
        b.get("text", "") for b in content
        if isinstance(b, dict) and b.get("type") == "text"
    )


def planner(state: AgentState) -> dict:
    """Turn the newest question into 2-3 self-contained search queries."""
    question = state["question"]
    # Earlier messages give context for follow-up questions
    history = "\n".join(
        f"{m.type}: {get_text(m)}" for m in state["messages"][:-1][-6:]
    )
    prompt = (
        "Conversation so far:\n" + (history or "(none)") + "\n\n"
        f"New question: {question}\n\n"
        "Write 2 or 3 short web search queries that cover this question. "
        "Each query must make sense on its own (replace words like 'it' or "
        "'that' using the conversation). One query per line, no numbering."
    )
    try:
        text = get_text(llm.invoke(prompt))
        queries = [q.strip("-*• \t") for q in text.splitlines() if q.strip()]
    except Exception:
        queries = []  
    
    return {"plan": queries[:3] or [question], "results": [], "attempts": 0}

from tools import web_search, search_documents


def researcher(state: AgentState) -> dict:
    """Run both tools on each planned query and collect the results."""
    found = []
    for query in state["plan"]:
        # Tool 1: the web. Tool 2: our local documents.
        found += web_search.invoke({"query": query})
        found += search_documents.invoke({"query": query})
    # Add to earlier results (matters when the evaluator sends us back here)
    return {
        "results": state.get("results", []) + found,
        "attempts": state.get("attempts", 0) + 1,
    }

MAX_ATTEMPTS = 3  # hard limit so the loop can never run forever


def evaluator(state: AgentState) -> dict:
    """Keep only valid results and collect their URLs as sources."""
    errors = [r["error"] for r in state["results"] if "error" in r]
    for e in errors:
        print(f"  [tool error] {e}")  # visible in the terminal for debugging
    good = [r for r in state["results"] if "error" not in r]
    sources = list(dict.fromkeys(r["url"] for r in good))  # unique, in order
    return {"results": good, "sources": sources}


def route_after_evaluation(state: AgentState) -> str:
    """Conditional edge: decide which node runs next."""
    # Count distinct SOURCES, not lines, so one file can't fake "enough"
    if len(state["sources"]) >= 3:
        return "responder"
    if state["attempts"] < MAX_ATTEMPTS:
        return "researcher"
    return "fallback"


def fallback(state: AgentState) -> dict:
    """Error case: tell the user honestly instead of crashing or guessing."""
    from langchain_core.messages import AIMessage
    msg = ("Sorry, I couldn't find reliable information on that. "
           "My search tools returned nothing useful. Please try rephrasing.")
    return {"messages": [AIMessage(content=msg)], "sources": []}

from langchain_core.messages import AIMessage


def responder(state: AgentState) -> dict:
    """Write the final answer using ONLY the collected results."""
    # Number each source so the model can cite [1], [2], ...
    sources = state["sources"]
    evidence = "\n".join(
        f"[{sources.index(r['url']) + 1}] {r['snippet']}"
        for r in state["results"]
    )
    prompt = (
        f"Question: {state['question']}\n\n"
        f"Evidence:\n{evidence}\n\n"
        "Answer the question clearly in a short paragraph, using ONLY the "
        "evidence above. Cite sources like [1] or [2]. If the evidence does "
        "not cover something, say so."
    )
    try:
        answer = get_text(llm.invoke(prompt))
    except Exception:
        answer = "Sorry, I hit an error while writing the answer. Please try again."
    
    source_list = "\n".join(f"[{i + 1}] {u}" for i, u in enumerate(sources))
    final = f"{answer}\n\nSources:\n{source_list}"
    return {"messages": [AIMessage(content=final)]}

if __name__ == "__main__":
    fake = {
        "question": "How efficient are solar panels?",
        "sources": ["local:solar_basics.txt"],
        "results": [{"url": "local:solar_basics.txt",
                     "snippet": "Typical residential panels have an efficiency of 18 to 23 percent."}],
    }
    print(responder(fake)["messages"][0].content)