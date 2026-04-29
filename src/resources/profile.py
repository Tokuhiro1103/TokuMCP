from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json


def register_resources_profile(mcp: FastMCP) -> None:
    @mcp.resource("portfolio://profile")
    def portfolio_profile() -> dict:
        return load_json("profile.json")
