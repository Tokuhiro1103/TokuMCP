from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response


def register_tools_work_history(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_work_history() -> dict:
        """Return education and work experience history."""
        try:
            work_history = load_json("work_history.json")
            return sanitize_response(work_history)
        except Exception as e:
            return {"error": f"Failed to load work history: {e}"}
