from __future__ import annotations

from mcp.server.fastmcp import FastMCP


def register_prompts_evaluate_fit(mcp: FastMCP) -> None:
    @mcp.prompt()
    def evaluate_fit(job_description: str) -> str:
        """Generate a fit-evaluation prompt for a provided job description."""
        return (
            "Evaluate this candidate's fit for the following Job Description. "
            "Include matching skills/experience, skill gaps, and an overall assessment.\n\n"
            f"Job Description:\n{job_description}"
        )
