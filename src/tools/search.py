from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import DEFAULT_TOP_K
from src.rag.chroma_client import query_public_collection
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_search(mcp: FastMCP) -> None:
    @mcp.tool()
    def search_about_toku(query: str) -> dict:
        """Search Toku's public profile knowledge base with semantic RAG retrieval."""
        try:
            hits = query_public_collection(query=query, top_k=DEFAULT_TOP_K)
            return sanitize_response({"query": query, "results": hits})
        except Exception:
            return tool_error("Failed to search profile knowledge.")
