"""List anything in rag_documents/ or data/public/ that must not be published (stage 4).

Usage:
    uv run python scripts/check_rag_safety.py

Exit code 1 if something is found. ingest.py runs the same check and refuses to
build the index until it passes. See src/rag/safety.py for what is checked.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.rag.safety import LOCAL_WORDS_FILE, published_files, scan_published_files  # noqa: E402


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    findings = scan_published_files()
    local = "found" if LOCAL_WORDS_FILE.exists() else "not found (built-in words only)"
    print(f"Checked {len(published_files())} files. Local word list: {local}.")
    for f in findings:
        print(f"{f.path}:{f.line}: {f.kind}: {f.text}")
    print("OK: nothing found." if not findings else f"{len(findings)} finding(s). Fix them before ingesting.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
