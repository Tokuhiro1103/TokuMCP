from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json


def register_resources_resume(mcp: FastMCP) -> None:
    @mcp.resource("portfolio://resume")
    def portfolio_resume() -> dict:
        return load_json("resume.json")
