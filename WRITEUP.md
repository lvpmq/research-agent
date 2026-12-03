# Write-up: Research Assistant Agent

## Architecture

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        planner(planner)
        researcher(researcher)
        evaluator(evaluator)
        responder(responder)
        fallback(fallback)
        __end__([<p>__end__</p>]):::last
        __start__ --> planner;
        evaluator -.-> fallback;
        evaluator -.-> researcher;
        evaluator -.-> responder;
        planner --> researcher;
        researcher --> evaluator;
        fallback --> __end__;
        responder --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
```

Five nodes: planner, researcher, evaluator, responder, fallback. A conditional
edge after the evaluator chooses between answering, retrying, or failing
gracefully. State is saved to SQLite after every step.

## Design decisions and trade-offs

- **Evaluator is plain code, not an LLM.** It counts distinct sources. This is
  fast, free and predictable, but it can't judge answer quality.
- **Two tools with different jobs.** Web search for fresh information, local
  documents for a controlled knowledge base. Both return the same format
  (title, url, snippet), so sources work the same way for both.
- **SQLite checkpointer.** Memory survives restarts and needs no server. The
  trade-off is that it's single-user, not meant for production scale.
- **Planner rewrites follow-up questions.** It uses chat history to turn
  "how do they compare to wind?" into standalone search queries.
- **Answers use only the retrieved evidence** and cite sources by number, which
  reduces made-up claims.

## Challenge I faced

The agent gave a weak answer on a follow-up question. The web search had
silently returned nothing, but the evaluator still said "enough material"
because it counted 3 lines from the same local file instead of 3 different
sources. I fixed it in two steps: the evaluator now counts distinct source
URLs, and the web search retries with a short pause (2s, 4s, 6s) because the
failures looked like rate limiting. I also print each tool error so failures
are visible in the terminal.

## What I would improve with more time

- Run the searches in parallel to cut waiting time
- Use an LLM to judge whether the evidence really answers the question
- Rank and de-duplicate sources, and fetch full pages instead of snippets
- Stream the answer as it is written
- Add automated tests for the router and the tools
- Replace keyword search with embeddings for the local documents