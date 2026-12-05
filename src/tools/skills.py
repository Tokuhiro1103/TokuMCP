# No `from __future__ import annotations` here: the parameter descriptions are
# built from the data inside register_*(), and FastMCP must evaluate those
# annotations where the local variables are visible.
from typing import Annotated, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from src.config import load_json
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_skills(mcp: FastMCP) -> None:
    categories = ", ".join(f"'{c}'" for c in sorted({s["category"] for s in load_json("skills.json").get("skills", [])}))

    @mcp.tool()
    def get_skills(
        category: Annotated[Optional[str], Field(description=f"Only skills in this category: {categories}.")] = None,
    ) -> dict:
        """Return Toku's skills with his proficiency, optionally filtered by category.

        Use this when asked about Toku's skills or technical abilities.
        """
        try:
            skills = load_json("skills.json").get("skills", [])
            if category:
                skills = [s for s in skills if s.get("category", "").lower() == category.lower()]
            return sanitize_response({"count": len(skills), "skills": skills})
        except Exception:
            return tool_error("Failed to load skills.")
