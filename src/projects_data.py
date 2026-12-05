"""Project lookup shared by the project tools and the project resource.

Project IDs match the portfolio's URL slugs (/projects/<id>). When an ID is
renamed, add `old: new` below so clients that still use the old ID (for
example an older deployment of the portfolio) keep working. Never reuse an
old ID for a different project.
"""

from __future__ import annotations

from src.config import load_json

RENAMED_PROJECT_IDS: dict[str, str] = {
    # 2026-12 (stage 3): aligned with the portfolio slugs
    "breath-sound-auth": "breath-biometric-auth",
    "notakto-game": "notakto",
    "practitioner-website": "hijiri-seitai",
    "portfolio-old": "portfolio-website-old",
    "code-network-hackathon": "my-future",
    "aws-audio-microservice": "voicemail-audio-manager",
}


def load_projects() -> list[dict]:
    return load_json("projects.json").get("projects", [])


def find_project(project_id: str) -> dict | None:
    """The project with this ID (or with the ID it was renamed to), else None."""
    wanted = RENAMED_PROJECT_IDS.get(project_id, project_id)
    return next((p for p in load_projects() if p.get("id") == wanted), None)
