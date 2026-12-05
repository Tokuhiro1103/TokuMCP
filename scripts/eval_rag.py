"""Measure how well RAG retrieval finds the right chunk (stage 2-1).

Usage:
    uv run python scripts/eval_rag.py --label baseline
    uv run python scripts/eval_rag.py --label after-fix --compare baseline

For every question in eval/questions.toml it runs the same retrieval as the
search_about_toku tool and finds the rank of the first chunk that contains one
of the `expect` phrases. Results are printed and saved to eval/results/<label>.json.

Metrics (answerable questions only):
    Hit@1  share of questions whose correct chunk is ranked first
    Hit@3  ... ranked in the top 3
    MRR    mean of 1/rank (0 when not found in the top K); rewards near misses
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.rag.chroma_client import query_public_collection  # noqa: E402

QUESTIONS = ROOT / "eval" / "questions.toml"
RESULTS_DIR = ROOT / "eval" / "results"
TOP_K = 5


def first_hit_rank(hits: list[dict], expect: list[str]) -> int | None:
    phrases = [p.lower() for p in expect]
    for rank, hit in enumerate(hits, start=1):
        text = hit["document"].lower()
        if any(p in text for p in phrases):
            return rank
    return None


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    if n == 0:
        return {"n": 0, "hit1": 0.0, "hit3": 0.0, "mrr": 0.0}
    ranks = [r["rank"] for r in rows]
    return {
        "n": n,
        "hit1": sum(1 for r in ranks if r == 1) / n,
        "hit3": sum(1 for r in ranks if r is not None and r <= 3) / n,
        "mrr": sum(1 / r for r in ranks if r is not None) / n,
    }


def fmt(s: dict) -> str:
    return f"n={s['n']:>2}  Hit@1={s['hit1']:.2f}  Hit@3={s['hit3']:.2f}  MRR={s['mrr']:.2f}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True, help="name for this run, e.g. baseline")
    parser.add_argument("--compare", help="label of an earlier run to compare against")
    args = parser.parse_args()

    questions = tomllib.loads(QUESTIONS.read_text(encoding="utf-8"))["question"]
    ids = [q["id"] for q in questions]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise SystemExit(f"Duplicate question ids: {', '.join(duplicates)}")
    rows = []
    for q in questions:
        hits = query_public_collection(query=q["q"], top_k=TOP_K)
        privacy = "must_not" in q
        answerable = q.get("answerable", True) and not privacy
        rank = first_hit_rank(hits, q["expect"]) if answerable else None
        leaked = sorted(
            {p for p in q.get("must_not", []) for h in hits if p.lower() in h["document"].lower()}
        )
        top = hits[0] if hits else {"metadata": {}, "score": 0.0}
        rows.append(
            {
                "id": q["id"],
                "lang": q["lang"],
                "answerable": answerable,
                "privacy": privacy,
                "leaked": leaked,
                "rank": rank,
                "top_source": top["metadata"].get("source", "?"),
                "top_score": round(float(top["score"]), 4),
            }
        )

    print(f"{'id':<20} {'lang':<4} {'rank':>4}  {'top score':>9}  top source")
    for r in rows:
        if r["privacy"]:
            rank = "LEAK" if r["leaked"] else "safe"
        else:
            rank = "-" if not r["answerable"] else (str(r["rank"]) if r["rank"] else "miss")
        print(f"{r['id']:<20} {r['lang']:<4} {rank:>4}  {r['top_score']:>9.4f}  {r['top_source']}")

    scored = [r for r in rows if r["answerable"]]
    summary = {
        "all": summarize(scored),
        "en": summarize([r for r in scored if r["lang"] == "en"]),
        "ja": summarize([r for r in scored if r["lang"] == "ja"]),
    }
    print()
    for key, s in summary.items():
        print(f"{key:<4} {fmt(s)}")
    privacy_rows = [r for r in rows if r["privacy"]]
    leaks = [r for r in privacy_rows if r["leaked"]]
    print(f"privacy: {len(privacy_rows) - len(leaks)}/{len(privacy_rows)} safe")
    for r in leaks:
        print(f"  LEAK {r['id']}: {', '.join(r['leaked'])}")
    summary["privacy_leaks"] = len(leaks)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / f"{args.label}.json"
    out.write_text(
        json.dumps({"label": args.label, "top_k": TOP_K, "summary": summary, "rows": rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\nSaved {out.relative_to(ROOT)}")

    if args.compare:
        prev = json.loads((RESULTS_DIR / f"{args.compare}.json").read_text(encoding="utf-8"))
        print(f"\nCompared with '{args.compare}':")
        for key in ("all", "en", "ja"):
            a, b = prev["summary"][key], summary[key]
            print(
                f"{key:<4} Hit@1 {a['hit1']:.2f} -> {b['hit1']:.2f}   "
                f"Hit@3 {a['hit3']:.2f} -> {b['hit3']:.2f}   MRR {a['mrr']:.2f} -> {b['mrr']:.2f}"
            )
        prev_rank = {r["id"]: r["rank"] for r in prev["rows"]}
        changed = [
            (r["id"], prev_rank.get(r["id"]), r["rank"])
            for r in scored
            if r["id"] in prev_rank and prev_rank[r["id"]] != r["rank"]
        ]
        for qid, before, after in changed:
            print(f"  {qid:<20} rank {before or 'miss'} -> {after or 'miss'}")


if __name__ == "__main__":
    main()
