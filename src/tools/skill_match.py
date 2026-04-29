from __future__ import annotations

import re

from mcp.server.fastmcp import FastMCP

from src.config import load_json
from src.security.filters import sanitize_response


def _tokenize(text: str) -> set[str]:
    return {token.lower() for token in re.findall(r"[A-Za-z0-9+#./-]+", text)}


def register_tools_skill_match(mcp: FastMCP) -> None:
    @mcp.tool()
    def check_skill_match(job_description: str) -> dict:
        """Analyze job description fit against Toku's skills and return match gaps."""
        try:
            skill_names = [s["name"] for s in load_json("skills.json").get("skills", [])]
            jd_tokens = _tokenize(job_description)
            matched = [name for name in skill_names if any(t in jd_tokens for t in _tokenize(name))]
            missing = [name for name in skill_names if name not in matched]
            match_rate = round((len(matched) / len(skill_names)) * 100, 2) if skill_names else 0.0
            return sanitize_response(
                {
                    "match_rate_percent": match_rate,
                    "matched_skills": matched,
                    "gap_skills": missing[:20],
                }
            )
        except Exception as e:
            return {"error": f"Failed to evaluate skill match: {e}"}
