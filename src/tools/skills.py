from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_skills(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_skills(category: Optional[str] = None) -> dict:
        """Return skills, optionally filtered by skill category."""
        try:
            skills = load_json("skills.json").get("skills", [])
            if category:
                skills = [s for s in skills if s.get("category", "").lower() == category.lower()]
            return sanitize_response({"count": len(skills), "skills": skills})
        except Exception:
            return tool_error("Failed to load skills.")
