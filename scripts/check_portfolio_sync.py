"""Report differences between the portfolio's project data and this server's (stage 3-2).

The two repositories each keep their own copy of the project facts (decision
"A" in docs: no generated files, no build-time dependency between them). This
script is the safety net that shows where the copies have drifted apart.

Usage:
    uv run python scripts/check_portfolio_sync.py --portfolio ../Portfolio_v2/web

Checks:
  - projects: IDs (must match), titles, tech stacks
  - career:   the period of each job / degree
  - skills:   every skill shown in the portfolio's SKILL section exists in skills.json
  - certs:    every certification in the portfolio's CAREER section is in resume.json

Exit code 1 if any project exists on only one side (IDs must match), 0 otherwise.
Other differences are reported for a human to review: some are intentional or
waiting for a decision (listed in KNOWN_DIFFERENCES).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Differences that are known and accepted for now (shown as "known", not "DIFF").
# Example: "career:qut": "QUT end month is on hold until the user decides."
KNOWN_DIFFERENCES: dict[str, str] = {}

# Different spellings of the same technology, after normalisation (see _norm).
_SAME_TECH = {
    "node": "nodejs",
    "tailwind": "tailwindcss",
    "awsec2": "ec2",
    "amazonecr": "ecr",
    "reactjs": "react",
}


def _norm(name: str) -> str:
    key = re.sub(r"[^a-z0-9#]", "", name.lower())
    return _SAME_TECH.get(key, key)


def _expand(tech: str) -> list[str]:
    """'AWS (ECS, ALB, SQS)' -> ['AWS', 'ECS', 'ALB', 'SQS']."""
    m = re.match(r"^(.*?)\s*\((.*)\)\s*$", tech)
    if not m:
        return [tech]
    return [m.group(1), *[part.strip() for part in m.group(2).split(",")]]


def read_portfolio_projects(web_dir: Path) -> dict[str, dict]:
    """Read web/data/projects/<slug>.ts without running TypeScript.

    Relies on the simple, generated layout of those files: `slug: "..."`,
    `title: "..."` and `techTags: [...]` each on one line.
    """
    projects = {}
    for path in sorted((web_dir / "data" / "projects").glob("*.ts")):
        if path.name in {"index.ts", "types.ts", "renamed-slugs.ts"}:
            continue
        text = path.read_text(encoding="utf-8")
        slug = re.search(r'^\s*slug: "([^"]+)"', text, re.M).group(1)
        title = re.search(r'^\s*title: "([^"]+)"', text, re.M).group(1)
        tags: list[str] = []
        for match in re.finditer(r"techTags: \[([^\]]*)\]", text):
            tags += re.findall(r'"([^"]+)"', match.group(1))
        projects[slug] = {"title": title, "tech": tags}
    return projects


def read_mcp_projects() -> dict[str, dict]:
    data = json.loads((ROOT / "data" / "public" / "projects.json").read_text(encoding="utf-8"))
    return {
        p["id"]: {"title": p["name"], "tech": [t for raw in p.get("tech_stack", []) for t in _expand(raw)]}
        for p in data["projects"]
    }


def _org_key(name: str) -> str:
    """'QUEENSLAND UNIVERSITY OF TECHNOLOGY(QUT)' and 'Queensland University of Technology (QUT)' -> same key."""
    return re.sub(r"[^a-z]", "", re.sub(r"\(.*?\)", "", name.lower()))


_CAREER_ENTRY = re.compile(r'id: "([^"]+)",\s*period: "([^"]+)",\s*org: "([^"]+)",\s*role: "([^"]+)"')


def _career_block(text: str, name: str) -> str:
    """The `export const <name> ... = [ ... ];` part of career.ts."""
    m = re.search(rf"export const {name}\b.*?\n\];", text, re.S)
    return m.group(0) if m else ""


def read_portfolio_career(web_dir: Path) -> dict[str, dict]:
    text = (web_dir / "data" / "career.ts").read_text(encoding="utf-8")
    block = _career_block(text, "workEntries") + _career_block(text, "educationEntries")
    entries = _CAREER_ENTRY.findall(block)
    return {_org_key(org): {"id": eid, "org": org, "period": period} for eid, period, org, _role in entries}


def read_portfolio_certifications(web_dir: Path) -> list[dict]:
    text = (web_dir / "data" / "career.ts").read_text(encoding="utf-8")
    entries = _CAREER_ENTRY.findall(_career_block(text, "certificationEntries"))
    return [{"id": eid, "org": org, "role": role} for eid, _period, org, role in entries]


def read_mcp_certifications() -> list[str]:
    data = json.loads((ROOT / "data" / "public" / "resume.json").read_text(encoding="utf-8"))
    return data.get("certifications", [])


def compare_certifications(portfolio: list[dict], mcp: list[str]) -> list[str]:
    """A portfolio certification matches when one resume.json entry names both its org and its score/title."""
    notes = []
    for cert in portfolio:
        words = [_norm(cert["org"])] + [_norm(w) for w in re.findall(r"[A-Za-z]{4,}|\d+(?:\.\d+)?", cert["role"])
                                        if w.lower() not in {"certified", "academic", "overall"}]
        if not any(all(w in _norm(m) for w in words) for m in mcp):
            notes.append(f"cert:{cert['id']}: {cert['org']} {cert['role']!r} is shown in the portfolio but not in resume.json")
    return notes


def read_mcp_career() -> dict[str, dict]:
    data = json.loads((ROOT / "data" / "public" / "work_history.json").read_text(encoding="utf-8"))
    rows = [(e["company"], e["period"]) for e in data.get("work_experience", [])]
    rows += [(e["institution"], e["period"]) for e in data.get("education", [])]
    return {_org_key(org): {"org": org, "period": period} for org, period in rows}


def compare_career(portfolio: dict[str, dict], mcp: dict[str, dict]) -> list[str]:
    notes = []
    for key in sorted(set(portfolio) | set(mcp)):
        p, m = portfolio.get(key), mcp.get(key)
        if not p or not m:
            notes.append(f"career: {(p or m)['org']!r} only in the {'portfolio' if p else 'MCP server'}")
        elif p["period"] != m["period"]:
            notes.append(f"career:{p['id']}: period  portfolio={p['period']!r}  mcp={m['period']!r}")
    return notes


def read_portfolio_skills(web_dir: Path) -> list[str]:
    """Titles in web/data/skills.ts, e.g. 'C# / .NET'."""
    text = (web_dir / "data" / "skills.ts").read_text(encoding="utf-8")
    return re.findall(r'\{ id: "[^"]+", title: "([^"]+)", icon:', text)


def read_mcp_skills() -> list[str]:
    data = json.loads((ROOT / "data" / "public" / "skills.json").read_text(encoding="utf-8"))
    return [s["name"] for s in data["skills"]]


def compare_skills(portfolio: list[str], mcp: list[str]) -> list[str]:
    """'C# / .NET' needs both 'C#' and '.NET'; 'GCP (Cloud Run)' counts as 'GCP' and 'Cloud Run'."""
    known = {_norm(part) for name in mcp for part in _expand(name)}
    notes = []
    for title in portfolio:
        missing = [part for part in (x.strip() for x in title.split(" / ")) if _norm(part) not in known]
        if missing:
            notes.append(f"skill:{_norm(title)}: {title!r} is shown in the portfolio but {missing} is not in skills.json")
    return notes


def compare(portfolio: dict[str, dict], mcp: dict[str, dict]) -> tuple[list[str], list[str]]:
    """Return (errors, notes)."""
    errors, notes = [], []
    for pid in sorted(set(portfolio) - set(mcp)):
        errors.append(f"{pid}: only in the portfolio")
    for pid in sorted(set(mcp) - set(portfolio)):
        errors.append(f"{pid}: only in the MCP server")

    for pid in sorted(set(portfolio) & set(mcp)):
        p, m = portfolio[pid], mcp[pid]
        p_title = p["title"].replace("_", " ").lower()
        if p_title not in m["title"].lower():
            notes.append(f"{pid}: title  portfolio={p['title']!r}  mcp={m['title']!r}")
        p_tech = {_norm(t): t for t in p["tech"]}
        m_tech = {_norm(t): t for t in m["tech"]}
        only_p = sorted(p_tech[k] for k in p_tech.keys() - m_tech.keys())
        only_m = sorted(m_tech[k] for k in m_tech.keys() - p_tech.keys())
        if only_p or only_m:
            notes.append(
                f"{pid}: tech  only in portfolio={only_p or '-'}  only in mcp={only_m or '-'}"
            )
    return errors, notes


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--portfolio", required=True, type=Path, help="path to Portfolio_v2/web")
    args = parser.parse_args()

    portfolio = read_portfolio_projects(args.portfolio)
    mcp = read_mcp_projects()
    errors, notes = compare(portfolio, mcp)
    notes += compare_career(read_portfolio_career(args.portfolio), read_mcp_career())
    portfolio_skills = read_portfolio_skills(args.portfolio)
    notes += compare_skills(portfolio_skills, read_mcp_skills())
    notes += compare_certifications(read_portfolio_certifications(args.portfolio), read_mcp_certifications())

    print(f"portfolio: {len(portfolio)} projects, {len(portfolio_skills)} skills; mcp: {len(mcp)} projects")
    for line in errors:
        print(f"ERROR  {line}")
    known = []
    for line in notes:
        key = line.split()[0].rstrip(":")  # "career:qut: period ..." -> "career:qut"
        if key in KNOWN_DIFFERENCES:
            known.append(f"known  {line}  ({KNOWN_DIFFERENCES[key]})")
        else:
            print(f"DIFF   {line}")
    for line in known:
        print(line)
    if not errors and len(known) == len(notes):
        print("OK: everything matches (apart from known differences).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
