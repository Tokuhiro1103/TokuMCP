from __future__ import annotations

import re

from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from src.config import load_json
from src.security.filters import sanitize_response
from src.tools.errors import tool_error

# Other ways a job description may name one of Toku's skills (lower case).
_ALIASES: dict[str, list[str]] = {
    "JavaScript": ["js", "ecmascript"],
    "TypeScript": ["ts"],
    "React": ["react.js", "reactjs"],
    "Next.js": ["nextjs"],  # not plain "next": "next steps" is common English
    "Node.js": ["nodejs"],  # not plain "node": "graph node", "edge node"
    "Express": ["express.js", "expressjs"],
    "Tailwind CSS": ["tailwind"],
    "Scikit-learn": ["sklearn", "scikit learn"],
    "RAG": ["retrieval-augmented generation", "retrieval augmented generation"],
    "MCP": ["model context protocol"],
    "Anthropic Claude API": ["claude", "anthropic"],
    "OpenAI API": ["openai", "gpt"],
    "AWS": ["amazon web services"],
    "PostgreSQL": ["postgres"],
    "Git": ["github", "gitlab"],
    "Bilingual (JA/EN)": ["bilingual", "japanese"],
    "Requirements Definition": ["requirements gathering", "requirements analysis"],
}

# Skill names that are also ordinary English words ("react to feedback",
# "express interest", "swift delivery"): matched only with the capital letter.
_CASE_SENSITIVE = {"React", "Express", "Swift"}

_NOTE = (
    "matched_skills lists Toku's skills that the job description mentions, with his "
    "proficiency. This is not a fit score: requirements in the job description that "
    "are not in Toku's skill list are not detected here, so read the job description "
    "to judge them."
)


def _mentions(text: str, term: str, case_sensitive: bool = False) -> bool:
    """True if `term` appears in `text` as a whole word/phrase.

    No letter or digit may touch either side, so "Git" does not match "GitHub"
    and "Java" does not match "JavaScript". A dot may not come right before the
    term either, so the alias "js" does not match the end of "Next.js" (a dot
    after it is fine: "... with Next.js."). re.escape keeps "C#" literal.
    """
    pattern = r"(?<![A-Za-z0-9.])" + re.escape(term) + r"(?![A-Za-z0-9])"
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.search(pattern, text, flags) is not None


def find_mentioned_skills(job_description: str, skills: list[dict]) -> list[dict]:
    text = job_description
    matched = []
    for skill in skills:
        name = skill["name"]
        if _mentions(text, name, case_sensitive=name in _CASE_SENSITIVE) or any(
            _mentions(text, alias) for alias in _ALIASES.get(name, [])
        ):
            matched.append(skill)
    # "React Native" also contains the whole word "React": only count React on
    # its own if it appears somewhere other than inside "React Native".
    names = {s["name"] for s in matched}
    if {"React", "React Native"} <= names and not _mentions(
        re.sub("react native", "", text, flags=re.IGNORECASE), "React", case_sensitive=True
    ) and not any(_mentions(text, a) for a in _ALIASES["React"]):
        matched = [s for s in matched if s["name"] != "React"]
    return matched


def register_tools_skill_match(mcp: FastMCP) -> None:
    @mcp.tool()
    def check_skill_match(
        job_description: Annotated[str, Field(description="The job description text to analyze.")],
    ) -> dict:
        """List which of Toku's skills a job description mentions, with his proficiency in each.

        Use this when asked how well Toku fits a specific role or job description.
        Returns material for judging fit, not a score: requirements the job asks for
        that are not in Toku's skill list must be judged from the job description itself.
        """
        try:
            skills = load_json("skills.json").get("skills", [])
            matched = find_mentioned_skills(job_description, skills)
            matched_names = {s["name"] for s in matched}
            return sanitize_response(
                {
                    "matched_skills": [
                        {
                            "name": s["name"],
                            "category": s.get("category"),
                            "proficiency": s.get("proficiency"),
                        }
                        for s in matched
                    ],
                    "other_toku_skills": [
                        s["name"] for s in skills if s["name"] not in matched_names
                    ],
                    "note": _NOTE,
                }
            )
        except Exception:
            return tool_error("Failed to evaluate skill match.")
