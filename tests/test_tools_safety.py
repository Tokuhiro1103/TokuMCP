import json

import pytest

from src.security.filters import REDACTED, sanitize_response
from src.tools.skill_match import find_mentioned_skills

SKILLS = [
    {"name": n, "category": "x", "proficiency": "intermediate"}
    for n in ["JavaScript", "React", "React Native", "Next.js", "C#", "Git", "Express",
              "Swift", "Anthropic Claude API", "Python", "Communication"]
]


def names(jd: str) -> list[str]:
    return [s["name"] for s in find_mentioned_skills(jd, SKILLS)]


# ---------- check_skill_match (TOOL-01) ----------

def test_skill_names_match_as_whole_phrases():
    assert names("We use Next.js and C# with Python.") == ["Next.js", "C#", "Python"]


def test_js_alias_does_not_match_inside_next_js():
    assert "JavaScript" not in names("Built with Next.js.")
    assert names("Strong JS skills.") == ["JavaScript"]


def test_github_alias_counts_as_git_but_api_alone_does_not_count_as_claude():
    assert names("Experience with GitHub Actions and a REST API.") == ["Git"]


def test_react_native_alone_does_not_count_as_react():
    assert names("Mobile role using React Native.") == ["React Native"]
    assert names("React and React Native.") == ["React", "React Native"]


def test_common_english_words_need_the_capital_letter():
    assert names("You will react to feedback and express ideas with swift delivery.") == []
    assert names("Backend in Express, iOS in Swift.") == ["Express", "Swift"]


def test_aliases_and_soft_skills():
    assert names("Strong JS and communication skills; Claude experience a plus.") == [
        "JavaScript", "Anthropic Claude API", "Communication"
    ]


# ---------- filter (SEC-06) ----------

@pytest.mark.parametrize(
    "text",
    [
        "Configured the IP address and visa sponsorship policy pages.",
        "Bachelor (Apr 2016 - Mar 2020), IELTS 6.5, version 1.5.8",
        "Feb 2024 - Dec 2025",
        "Scored 0.84 at k=5",
    ],
)
def test_ordinary_text_is_left_alone(text):
    assert sanitize_response(text) == text


@pytest.mark.parametrize(
    "text",
    ["Mail me at someone@example.com", "Call +61 412 345 678", "Call 0412-345-678", "TEL 090-1234-5678"],
)
def test_contact_details_are_masked(text):
    assert REDACTED in sanitize_response(text)


def test_filter_reaches_nested_values():
    data = {"a": [{"b": "x@example.org"}], "n": 3}
    assert sanitize_response(data) == {"a": [{"b": REDACTED}], "n": 3}


# ---------- generic errors (SEC-07) ----------

def test_tool_error_does_not_leak_internal_details(monkeypatch, caplog):
    import src.tools.skills as skills_module
    from mcp.server.fastmcp import FastMCP

    def boom(_name):
        raise FileNotFoundError(r"C:\secret\path\skills.json")

    mcp = FastMCP("test")
    skills_module.register_tools_skills(mcp)  # registration reads the data (for the description)
    monkeypatch.setattr(skills_module, "load_json", boom)  # ...so break loading only afterwards
    tool = mcp._tool_manager.get_tool("get_skills")
    result = tool.fn()
    assert result == {"error": "Failed to load skills."}
    assert "secret" not in json.dumps(result)
    assert "secret" in caplog.text  # the detail is still in the server log


# ---------- resources are filtered too (SEC-06) ----------

def test_resources_pass_through_the_filter(monkeypatch):
    import src.resources.profile as profile_module
    from mcp.server.fastmcp import FastMCP

    monkeypatch.setattr(profile_module, "load_json", lambda _n: {"email": "x@example.org", "name": "Toku"})
    mcp = FastMCP("test")
    profile_module.register_resources_profile(mcp)
    fn = mcp._resource_manager._resources["portfolio://profile"].fn
    assert fn() == {"email": REDACTED, "name": "Toku"}
