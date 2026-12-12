from urllib.parse import urlsplit

from langchain_core.tools import BaseTool, tool
from langchain_tavily import TavilySearch

SEARCH_TOOL_NAME = "search"


def build_search_tool() -> BaseTool:
    tavily = TavilySearch(max_results=5)

    @tool(SEARCH_TOOL_NAME)
    async def search(query: str) -> list[dict[str, str]]:
        """Search for up-to-date information to help plan travel in Brazil."""
        response = await tavily.ainvoke({"query": query})
        if "error" in response:
            error = response["error"]
            if isinstance(error, Exception):
                raise error
            raise RuntimeError("Tavily search failed")
        return [
            {
                "title": result.get("title") or "",
                "url": _source_url(result.get("url") or ""),
                "snippet": result.get("content") or "",
            }
            for result in response["results"]
        ]

    return search


def _source_url(value: str) -> str:
    try:
        url = urlsplit(value)
        return value if url.scheme in {"http", "https"} and url.hostname else ""
    except ValueError:
        return ""
