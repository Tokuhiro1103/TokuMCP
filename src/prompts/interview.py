from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP


def register_prompts_interview(mcp: FastMCP) -> None:
    @mcp.prompt()
    def interview_toku(role: str, focus_area: Optional[str] = None) -> str:
        """Generate an interview prompt tailored for role and optional focus area."""
        focus = focus_area or "general technical competency"
        return (
            f"Please conduct a technical interview for a {role} position. "
            f"Use Toku's background and projects as context, and generate high-quality "
            f"questions focusing on {focus}."
        )
