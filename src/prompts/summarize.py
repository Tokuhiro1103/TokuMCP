from __future__ import annotations

from mcp.server.fastmcp import FastMCP


def register_prompts_summarize(mcp: FastMCP) -> None:
    @mcp.prompt()
    def summarize_toku(audience: str, language: str) -> str:
        """Generate a profile summary prompt for target audience and language."""
        return (
            f"Create a profile summary of this person for {audience}. "
            f"Write the summary in {language}."
        )
