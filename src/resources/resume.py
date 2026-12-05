from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response


def register_resources_resume(mcp: FastMCP) -> None:
    @mcp.resource("portfolio://resume")
    def portfolio_resume() -> dict:
        return sanitize_response(load_json("resume.json"))
