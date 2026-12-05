from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_projects(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_projects(tech: Optional[str] = None, category: Optional[str] = None) -> dict:
        """Return project list, optionally filtered by technology and category."""
        try:
            projects = load_json("projects.json").get("projects", [])
            filtered = projects
            if category:
                filtered = [
                    p
                    for p in filtered
                    if p.get("category", "").lower() == category.lower()
                ]
            if tech:
                filtered = [
                    p
                    for p in filtered
                    if any(tech.lower() in t.lower() for t in p.get("tech_stack", []))
                ]
            return sanitize_response({"count": len(filtered), "projects": filtered})
        except Exception:
            return tool_error("Failed to load projects.")

    @mcp.tool()
    def get_project_detail(project_id: str) -> dict:
        """Return detailed information for one project by project_id."""
        try:
            projects = load_json("projects.json").get("projects", [])
            project = next((p for p in projects if p.get("id") == project_id), None)
            if not project:
                return {"error": f"Project not found: {project_id}"}
            return sanitize_response(project)
        except Exception:
            return tool_error("Failed to load project detail.")
