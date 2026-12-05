from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response


def register_resources_profile(mcp: FastMCP) -> None:
    @mcp.resource("portfolio://profile")
    def portfolio_profile() -> dict:
        return sanitize_response(load_json("profile.json"))
