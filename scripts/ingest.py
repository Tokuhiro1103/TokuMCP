"""Build the public RAG index from rag_documents/ (every .md file, subfolders included).

Usage:
    uv run python scripts/ingest.py

Steps (the order follows the update process in Toku's self/REQUIREMENTS.md 4.6):
1. Safety check: stop if anything that must not be published is found.
2. Chunk every document along its headings.
3. Write a preview to build-output/ (git-ignored):
     chunks.md      every chunk exactly as it goes into the index
     manifest.json  chunk id -> content hash
     diff.md        chunks added / changed / removed since the previous build
4. Rebuild the index.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import BASE_DIR, RAG_DIR  # noqa: E402
from src.rag.chroma_client import collection_space, rebuild_collection  # noqa: E402
from src.rag.chunking import chunk_markdown  # noqa: E402
from src.rag.safety import scan_published_files  # noqa: E402

BUILD_OUTPUT = BASE_DIR / "build-output"


def infer_category(rel_path: str) -> str:
    if rel_path.startswith("projects/") or "project" in rel_path:
        return "projects"
    if "skill" in rel_path:
        return "skills"
    if "career" in rel_path or "history" in rel_path or rel_path.startswith("work/"):
        return "career"
    return "general"


def collect_chunks() -> tuple[list[str], list[str], list[dict[str, str]], int]:
    ids: list[str] = []
    docs: list[str] = []
    metas: list[dict[str, str]] = []
    files = sorted(Path(RAG_DIR).rglob("*.md"))
    for file_path in files:
        rel = file_path.relative_to(RAG_DIR).as_posix()  # e.g. "projects/notakto.md"
        stem = rel.removesuffix(".md").replace("/", "__")
        for idx, chunk in enumerate(chunk_markdown(file_path.read_text(encoding="utf-8"))):
            ids.append(f"{stem}-{idx}")
            docs.append(chunk.text)
            metas.append({"source": rel, "heading": chunk.heading, "category": infer_category(rel)})
    return ids, docs, metas, len(files)


def write_preview(ids: list[str], docs: list[str], metas: list[dict[str, str]]) -> str:
    BUILD_OUTPUT.mkdir(exist_ok=True)
    manifest_path = BUILD_OUTPUT / "manifest.json"
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest = {i: hashlib.sha256(d.encode("utf-8")).hexdigest()[:16] for i, d in zip(ids, docs)}

    added = [i for i in manifest if i not in previous]
    changed = [i for i in manifest if i in previous and previous[i] != manifest[i]]
    removed = [i for i in previous if i not in manifest]

    lines = [f"# Chunks in the index ({len(ids)})", ""]
    for i, d, m in zip(ids, docs, metas):
        lines += [f"---", f"### `{i}`  ({m['source']}, {len(d)} chars)", "", d, ""]
    (BUILD_OUTPUT / "chunks.md").write_text("\n".join(lines), encoding="utf-8")

    diff = ["# Changes since the previous build", ""]
    for title, items in (("Added", added), ("Changed", changed), ("Removed", removed)):
        diff.append(f"## {title} ({len(items)})")
        diff += [f"- `{i}`" for i in items] or ["- (none)"]
        diff.append("")
    (BUILD_OUTPUT / "diff.md").write_text("\n".join(diff), encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return f"{len(added)} added, {len(changed)} changed, {len(removed)} removed"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    findings = scan_published_files()
    if findings:
        for f in findings:
            print(f"{f.path}:{f.line}: {f.kind}: {f.text}")
        print(f"Stopped: {len(findings)} safety finding(s). See scripts/check_rag_safety.py.")
        return 1

    ids, docs, metas, n_files = collect_chunks()
    changes = write_preview(ids, docs, metas)
    rebuild_collection(ids=ids, documents=docs, metadatas=metas)
    print(f"Ingested {len(docs)} chunks from {n_files} files (distance: {collection_space()}).")
    print(f"Preview: build-output/chunks.md ({changes} since the previous build).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
