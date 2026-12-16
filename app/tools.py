from datetime import datetime
from ddgs import DDGS
from langchain_core.tools import tool


@tool
def get_time() -> str:
    """Get the current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


@tool
def search(query: str) -> str:
    """Search the web and return the top results."""
    for backend in ["duckduckgo", "bing", "auto"]:
        try:
            results = DDGS().text(query, max_results=4, backend=backend)
            return "\n\n".join(f"{r['title']}: {r['body']}" for r in results)
        except Exception:
            continue
    return "Search failed. Answer from general knowledge and say so."