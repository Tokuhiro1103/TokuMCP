from __future__ import annotations

from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from src.config import DEFAULT_TOP_K
from src.rag.chroma_client import query_public_collection
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_search(mcp: FastMCP) -> None:
    @mcp.tool()
    def search_about_toku(
        query: Annotated[str, Field(description="What to look up, in English or Japanese (e.g. 'Why did Toku become an engineer?').")],
    ) -> dict:
        """Search Toku's public profile knowledge base with semantic RAG retrieval.

        Use this for open-ended questions about Toku's background, personality, hobbies,
        values, career motivation, or anything the more specific tools do not cover.
        """
        try:
            hits = query_public_collection(query=query, top_k=DEFAULT_TOP_K)
            return sanitize_response({"query": query, "results": hits})
        except Exception:
            return tool_error("Failed to search profile knowledge.")
