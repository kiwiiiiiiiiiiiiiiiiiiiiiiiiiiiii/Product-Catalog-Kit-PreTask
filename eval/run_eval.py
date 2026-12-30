"""Top-1 accuracy for search_products over eval/queries.json.

Top-1 = the highest-ranked candidate is the expected product, whatever the
status (auto-selected or needs-clarification). Also reports how often search
auto-selected, and whether those auto-selections were right.

Usage: python eval/run_eval.py <label>
Writes eval/results_<label>.json and prints failing query names.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.services.search import HybridSearch  # noqa: E402


def main(label: str = "run") -> int:
    queries = json.loads((ROOT / "eval" / "queries.json").read_text(encoding="utf-8"))
    engine = HybridSearch()
    rows = []
    for q in queries:
        outcome = engine.search(q["query"])
        top_id = outcome.top.row["id"] if outcome.top else None
        rows.append({
            "query": q["query"],
            "expected_id": q["expected_id"],
            "top_id": top_id,
            "top1_hit": top_id == q["expected_id"],
            "status": outcome.status,
            "top_score": outcome.top.score if outcome.top else 0.0,
        })

    top1 = sum(r["top1_hit"] for r in rows)
    auto = [r for r in rows if r["status"] == "auto_selected"]
    auto_right = sum(r["top1_hit"] for r in auto)
    fails = [r["query"] for r in rows if not r["top1_hit"]]
    clarify = [r for r in rows if r["status"] == "needs_clarification"]
    none = [r for r in rows if r["status"] == "no_results"]

    summary = {
        "label": label,
        "top1_accuracy": f"{top1}/{len(rows)}",
        "top1_hits": top1,
        "total": len(rows),
        "auto_selected": len(auto),
        "auto_selected_correct": auto_right,
        "needs_clarification": len(clarify),
        "no_results": len(none),
        "failing_queries": fails,
        "rows": rows,
    }
    out = ROOT / "eval" / f"results_{label}.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Run: {label}")
    print(f"Top-1 accuracy: {top1}/{len(rows)}")
    print(f"Auto-selected: {len(auto)} (correct: {auto_right}); needs_clarification: {len(clarify)}; no_results: {len(none)}")
    print(f"Failing queries ({len(fails)}):")
    for r in rows:
        if not r["top1_hit"]:
            print(f"  - {r['query']!r}: expected {r['expected_id']}, got {r['top_id']} (score {r['top_score']}, {r['status']})")
    print(f"Wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "run"))
