from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_work_history(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_work_history() -> dict:
        """Return Toku's education and work experience history.

        Use this when asked about Toku's career, education, or work experience.
        """
        try:
            work_history = load_json("work_history.json")
            return sanitize_response(work_history)
        except Exception:
            return tool_error("Failed to load work history.")
