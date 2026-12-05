import pytest
from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.tools.projects import register_tools_projects
from src.tools.skills import register_tools_skills
from src.tools.work_history import register_tools_work_history


@pytest.fixture(scope="module")
def tools():
    mcp = FastMCP("test")
    register_tools_projects(mcp)
    register_tools_skills(mcp)
    register_tools_work_history(mcp)
    return lambda name: mcp._tool_manager.get_tool(name).fn


def test_projects_data_exists() -> None:
    data = load_json("projects.json")
    assert "projects" in data
    assert len(data["projects"]) > 0


def test_every_project_has_a_unique_id() -> None:
    ids = [p["id"] for p in load_json("projects.json")["projects"]]
    assert len(ids) == len(set(ids))


def test_get_projects_without_filters_returns_all(tools):
    result = tools("get_projects")()
    assert result["count"] == len(load_json("projects.json")["projects"])


def test_get_projects_filters_by_tech_case_insensitively(tools):
    result = tools("get_projects")(tech="python")
    assert result["count"] > 0
    assert all(any("python" in t.lower() for t in p["tech_stack"]) for p in result["projects"])


def test_get_projects_filters_by_category(tools):
    result = tools("get_projects")(category="ai/ml")
    assert result["count"] > 0
    assert all(p["category"].lower() == "ai/ml" for p in result["projects"])


def test_get_projects_unknown_filter_returns_empty_list(tools):
    assert tools("get_projects")(tech="COBOL") == {"count": 0, "projects": []}


def test_get_project_detail(tools):
    assert tools("get_project_detail")(project_id="jarvis")["id"] == "jarvis"
    assert "error" in tools("get_project_detail")(project_id="does-not-exist")


def test_get_skills_by_category(tools):
    result = tools("get_skills")(category="LANGUAGE")
    assert result["count"] > 0
    assert {s["category"] for s in result["skills"]} == {"language"}


def test_get_work_history_has_entries(tools):
    data = tools("get_work_history")()
    assert data and "error" not in data


# ---------- renamed project IDs (stage 3) ----------

from src.projects_data import RENAMED_PROJECT_IDS, load_projects  # noqa: E402


def test_renamed_ids_point_to_existing_projects_and_are_not_reused():
    ids = {p["id"] for p in load_projects()}
    for old, new in RENAMED_PROJECT_IDS.items():
        assert new in ids, f"{old} -> {new}: target missing"
        assert old not in ids, f"{old} is still a live ID"


@pytest.mark.parametrize("old,new", sorted(RENAMED_PROJECT_IDS.items()))
def test_old_project_ids_still_work(tools, old, new):
    assert tools("get_project_detail")(project_id=old)["id"] == new


def test_project_resource_accepts_old_ids():
    from src.resources.projects import register_resources_projects

    mcp = FastMCP("test")
    register_resources_projects(mcp)
    template = next(iter(mcp._resource_manager._templates.values()))
    assert template.fn(project_id="notakto-game")["id"] == "notakto"
