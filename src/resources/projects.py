from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response


def register_resources_projects(mcp: FastMCP) -> None:
    @mcp.resource("portfolio://projects/{project_id}")
    def portfolio_project(project_id: str) -> dict:
        projects = load_json("projects.json").get("projects", [])
        project = next((p for p in projects if p.get("id") == project_id), None)
        if project is None:
            return {"error": f"Project not found: {project_id}"}
        return sanitize_response(project)
