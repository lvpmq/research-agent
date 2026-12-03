# Research Assistant Agent (LangGraph)

A multi-turn research agent built with LangGraph. It plans search queries,
researches using two tools, checks the quality of what it found, and answers
with numbered sources. Conversations are saved to disk, so memory survives
restarts.

## How it works

START -> planner -> researcher -> evaluator -> responder -> END
                        ^             |
                        |-- retry ----|   (if too few sources, max 3 rounds)
                                      |-> fallback -> END   (if retries fail)

- **planner**: turns the question (plus chat history) into 2-3 search queries
- **researcher**: runs both tools on each query
- **evaluator**: drops failed results and collects distinct sources
- **conditional edge**: enough sources -> responder, too few -> retry,
  out of attempts -> fallback
- **responder**: writes the answer using only the evidence, with citations
- **fallback**: honest "I couldn't find anything" message instead of a crash

## Tools

1. `web_search`: DuckDuckGo search (no API key needed), with retry and backoff
2. `search_documents`: keyword search over local `.txt` files in `docs/`

## Setup

1. Install Python 3.12 (3.14 is too new for some packages)
2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Get a free Gemini API key at https://aistudio.google.com
5. Create a `.env` file in the project folder:
   ```
   GOOGLE_API_KEY=your_key_here
   ```
6. Run:
   ```
   python main.py
   ```

## Try it

```
You: How efficient are solar panels?
You: And how do they compare to wind?     <- follow-up, no topic mentioned
(type quit, run again)
You: Which one is cheaper?                <- memory survives restart
```

## Error handling

- Failed searches are retried with a short pause (2s, 4s, 6s)
- Failed results are filtered out and printed as `[tool error]`
- Retry loop is capped at 3 rounds, then the agent says honestly it could not
  find reliable information

## Persistence

Conversation state is stored in `memory.db` (SQLite) using LangGraph's
`SqliteSaver`. The `thread_id` in `main.py` identifies the conversation.
Change it to start a fresh one.

## Project structure

```
main.py     chat loop
graph.py    builds the graph and attaches the SQLite checkpointer
nodes.py    planner, researcher, evaluator, responder, fallback
tools.py    web_search and search_documents
state.py    shared state definition
docs/       local documents for search_documents
```