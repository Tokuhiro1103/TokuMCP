import pytest
from mcp.server.fastmcp import FastMCP

from src.prompts.evaluate import register_prompts_evaluate_fit
from src.prompts.interview import register_prompts_interview
from src.prompts.summarize import register_prompts_summarize


@pytest.fixture(scope="module")
def prompts():
    mcp = FastMCP("test")
    register_prompts_interview(mcp)
    register_prompts_evaluate_fit(mcp)
    register_prompts_summarize(mcp)
    return lambda name: mcp._prompt_manager.get_prompt(name).fn


def test_evaluate_fit_includes_the_job_description(prompts):
    text = prompts("evaluate_fit")(job_description="Senior React developer")
    assert "Senior React developer" in text


def test_interview_uses_role_and_default_focus(prompts):
    text = prompts("interview_toku")(role="Frontend Engineer")
    assert "Frontend Engineer" in text and "general technical competency" in text
    assert "accessibility" in prompts("interview_toku")(role="X", focus_area="accessibility")


def test_summarize_mentions_audience_and_language(prompts):
    text = prompts("summarize_toku")(audience="recruiters", language="Japanese")
    assert "recruiters" in text and "Japanese" in text
