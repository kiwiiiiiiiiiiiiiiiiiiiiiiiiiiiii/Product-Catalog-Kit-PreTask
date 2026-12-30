import json

from app.services.catalog_adapter import get_api
from app.services.formatting import MAX_RESULT_CHARS, fit, json_len, product_details


def test_longest_catalog_row_is_truncated_under_cap():
    row = get_api().get_product("P-0061")
    assert len(json.dumps(row)) > MAX_RESULT_CHARS  # the kit row really is too big
    out = product_details(row)
    assert json_len(out) <= MAX_RESULT_CHARS
    assert out["id"] == "P-0061" and out["description"].endswith("…")


def test_fit_drops_descriptions_first_then_message():
    payload = {
        "status": "needs_clarification",
        "options": [product_details(get_api().get_product("P-0061")) for _ in range(3)],
        "message": "x" * 3000,
    }
    out = fit(payload)
    assert json_len(out) <= MAX_RESULT_CHARS
    assert "description" not in out["options"][0]


def test_api_returns_copies_and_filters_category_itself():
    api = get_api()
    row = api.get_product("P-0001")
    row["name"] = "MUTATED"
    assert api.get_product("P-0001")["name"] != "MUTATED"
    res = api.search("cable", category="Electrical", limit=100)
    assert all(r["category"] == "Electrical" for r in res)
