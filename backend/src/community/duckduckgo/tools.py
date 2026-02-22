"""
DuckDuckGo Web Search Tool - Free web search without API key.
"""

import json
import logging

from langchain.tools import tool

from src.config import get_app_config

logger = logging.getLogger(__name__)


def _search_text(query: str, max_results: int = 5, region: str = "wt-wt") -> list[dict]:
    try:
        from ddgs import DDGS
    except ImportError:
        logger.error("ddgs library not installed. Run: pip install ddgs")
        return []

    ddgs = DDGS(timeout=30)
    try:
        results = ddgs.text(query, region=region, max_results=max_results)
        return list(results) if results else []
    except Exception as e:
        logger.error(f"Failed to search: {e}")
        return []


@tool("web_search", parse_docstring=True)
def web_search_tool(query: str) -> str:
    """Search the web.

    Args:
        query: The query to search for.
    """
    config = get_app_config().get_tool_config("web_search")
    max_results = 5
    if config is not None and "max_results" in config.model_extra:
        max_results = config.model_extra.get("max_results", max_results)

    results = _search_text(query=query, max_results=max_results)

    if not results:
        return json.dumps({"error": "No results found", "query": query}, ensure_ascii=False)

    normalized_results = [
        {
            "title": r.get("title", ""),
            "url": r.get("href", ""),
            "snippet": r.get("body", ""),
        }
        for r in results
    ]
    return json.dumps(normalized_results, indent=2, ensure_ascii=False)
