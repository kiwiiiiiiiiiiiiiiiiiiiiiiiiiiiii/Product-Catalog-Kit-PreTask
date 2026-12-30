import json
from pathlib import Path

from app.services.search import get_search

ROOT = Path(__file__).resolve().parent.parent


def test_auto_selects_exact_code():
    out = get_search().search("FST-HB-M12X50")
    assert out.status == "auto_selected" and out.top.row["id"] == "P-0001"


def test_clarification_returns_up_to_five_options():
    out = get_search().search("hex bolt m12 50")
    assert out.status in {"needs_clarification", "auto_selected"}
    if out.status == "needs_clarification":
        assert out.question and 2 <= len(out.hits) <= 5
        assert out.hits[0].row["id"] == "P-0001"


def test_no_results_is_friendly():
    out = get_search().search("zzzz nonexistent widget qqq")
    assert out.status == "needs_clarification" or out.status == "no_results"
    if out.status == "no_results":
        assert out.suggestions


def test_eval_top1_accuracy_is_17_of_20():
    queries = json.loads((ROOT / "eval" / "queries.json").read_text(encoding="utf-8"))
    engine = get_search()
    hits = [engine.search(q["query"]).top.row["id"] == q["expected_id"] for q in queries]
    assert sum(hits) == 17, [q["query"] for q, h in zip(queries, hits) if not h]

def test_torqmax_auto_selects_code_match_over_name_match():
    out = get_search().search("TORQMAX")
    assert out.status == "auto_selected" and out.top.row["id"] == "P-0043"