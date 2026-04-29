from src.config import load_json


def test_projects_data_exists() -> None:
    data = load_json("projects.json")
    assert "projects" in data
    assert len(data["projects"]) > 0
