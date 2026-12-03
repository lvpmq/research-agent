import time
from ddgs import DDGS
from langchain_core.tools import tool


@tool
def web_search(query: str) -> list[dict]:
    """Search the web and return a list of results (title, url, snippet)."""
    last_error = "unknown"
    for attempt in range(3):
        try:
            results = DDGS().text(query, max_results=5)
          
            return [
                {"title": r["title"], "url": r["href"], "snippet": r["body"]}
                for r in results
            ]
        except Exception as e:
            last_error = str(e)
            time.sleep(2 * (attempt + 1)) 
 
    return [{"error": f"web_search failed after 3 tries: {last_error}"}]

from pathlib import Path

DOCS_DIR = Path(__file__).parent / "docs"


@tool
def search_documents(query: str) -> list[dict]:
    """Search the local .txt documents for lines matching the query words."""
    try:
        words = [w.lower() for w in query.split() if len(w) > 3]
        results = []
        for file in DOCS_DIR.glob("*.txt"):
            for line in file.read_text(encoding="utf-8").splitlines():
                # Count how many query words appear in this line
                score = sum(w in line.lower() for w in words)
                if score > 0:
                    results.append({"title": file.name, "url": f"local:{file.name}",
                                    "snippet": line, "score": score})
        # Best matches first, keep the top 3
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:3] or [{"error": "no matching local documents"}]
    except Exception as e:
        return [{"error": f"search_documents failed: {e}"}]

if __name__ == "__main__":
  
        print(search_documents.invoke({"query": "solar panel efficiency"}))
    