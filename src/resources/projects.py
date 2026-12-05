from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.projects_data import find_project
from src.security.filters import sanitize_response


def register_resources_projects(mcp: FastMCP) -> None:
    @mcp.resource("portfolio://projects/{project_id}")
    def portfolio_project(project_id: str) -> dict:
        project = find_project(project_id)
        if project is None:
            return {"error": f"Project not found: {project_id}"}
        return sanitize_response(project)
