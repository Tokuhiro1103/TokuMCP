# No `from __future__ import annotations` here: the parameter descriptions are
# built from the data inside register_*(), and FastMCP must evaluate those
# annotations where the local variables are visible.
from typing import Annotated, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from src.projects_data import find_project, load_projects
from src.security.filters import sanitize_response
from src.tools.errors import tool_error


def register_tools_projects(mcp: FastMCP) -> None:
    # Examples in the descriptions come from the data, so they never go stale.
    projects = load_projects()
    categories = ", ".join(f"'{c}'" for c in sorted({p["category"] for p in projects}))
    example_ids = ", ".join(f"'{p['id']}'" for p in projects[:3])

    @mcp.tool()
    def get_projects(
        tech: Annotated[Optional[str], Field(description="Only projects whose tech stack contains this text, case-insensitive (e.g. 'React', 'Python').")] = None,
        category: Annotated[Optional[str], Field(description=f"Only projects in this category: {categories}.")] = None,
    ) -> dict:
        """Return Toku's projects, optionally filtered by technology and category.

        Use this when asked about Toku's projects or portfolio. Each project's `id` is also
        its page on the portfolio site: /projects/<id>.
        """
        try:
            filtered = load_projects()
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
    def get_project_detail(
        project_id: Annotated[str, Field(description=f"Project ID from get_projects (e.g. {example_ids}).")],
    ) -> dict:
        """Return the structured summary of one project: description, role, tech stack, highlights.

        Use this when asked about a specific project. It holds short facts only; for the
        challenges he faced, how he solved them, design decisions or lessons learned,
        also call search_about_toku.
        """
        try:
            project = find_project(project_id)
            if not project:
                return {"error": f"Project not found: {project_id}"}
            return sanitize_response(project)
        except Exception:
            return tool_error("Failed to load project detail.")
