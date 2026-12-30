import asyncio
import json

from app.services.formatting import MAX_RESULT_CHARS
from app.state import add_shortlist_items
from app.tools import ALL_TOOLS, add_to_shortlist, get_product_details, search_products, view_shortlist


def _msg_len(cmd) -> int:
    return len(cmd.update["messages"][0].content)


def test_injected_args_are_hidden_from_model_schema():
    for t in ALL_TOOLS:
        props = t.tool_call_schema.model_json_schema().get("properties", {})
        assert "state" not in props and "tool_call_id" not in props, t.name


def test_search_tool_auto_select_updates_state():
    cmd = search_products.func(query="FST-HB-M12X50", tool_call_id="c1", state={})
    assert cmd.update["selected_product"]["id"] == "P-0001"
    assert cmd.update["candidates"] == ["P-0001"]
    assert _msg_len(cmd) <= MAX_RESULT_CHARS


def test_search_tool_clarification_payload_fits_budget():
    cmd = search_products.func(query="cable", tool_call_id="c1", state={})
    body = json.loads(cmd.update["messages"][0].content)
    assert body["status"] == "needs_clarification"
    assert len(body["options"]) <= 5 and body["question"]
    assert _msg_len(cmd) <= MAX_RESULT_CHARS
    assert cmd.update["candidates"] == [o["id"] for o in body["options"]]


def test_async_product_details_ok_and_not_found():
    ok = asyncio.run(get_product_details.coroutine(product_id="P-0061", tool_call_id="c1", state={}))
    body = json.loads(ok.update["messages"][0].content)
    assert body["status"] == "ok" and body["product"]["id"] == "P-0061"
    assert _msg_len(ok) <= MAX_RESULT_CHARS
    missed = asyncio.run(get_product_details.coroutine(product_id="P-9999", tool_call_id="c2", state={}))
    assert json.loads(missed.update["messages"][0].content)["status"] == "not_found"


def test_add_to_shortlist_rejects_invalid_quantity():
    cmd = add_to_shortlist.func(product_id="P-0001", quantity=0, tool_call_id="c1", state={"candidates": ["P-0001"]})
    body = json.loads(cmd.update["messages"][0].content)
    assert body["status"] == "invalid_quantity" and "shortlist" not in cmd.update


def test_add_to_shortlist_rejects_invented_id():
    state = {"candidates": ["P-0001"], "shortlist": []}
    cmd = add_to_shortlist.func(product_id="P-9999", quantity=1, tool_call_id="c1", state=state)
    body = json.loads(cmd.update["messages"][0].content)
    assert body["status"] == "unknown_product" and "shortlist" not in cmd.update


def test_add_to_shortlist_requires_a_search_even_in_a_fresh_session():
    cmd = add_to_shortlist.func(product_id="P-0001", quantity=1, tool_call_id="c1", state={})
    body = json.loads(cmd.update["messages"][0].content)
    assert body["status"] == "unknown_product" and "shortlist" not in cmd.update


def test_search_remembers_ids_across_batch_searches():
    first = search_products.func(query="FST-HB-M12X50", tool_call_id="c1", state={})
    state = {"candidates": first.update["candidates"]}
    second = search_products.func(query="CBL-PVC-25", tool_call_id="c2", state=state)
    assert second.update["candidates"] == ["P-0001", "P-0011"]
    # Both products can now be added in one turn.
    state["candidates"] = second.update["candidates"]
    state["shortlist"] = []
    for pid, qty in (("P-0001", 5), ("P-0011", 3)):
        cmd = add_to_shortlist.func(product_id=pid, quantity=qty, tool_call_id=f"a{pid}", state=state)
        assert json.loads(cmd.update["messages"][0].content)["status"] == "added"


def test_add_to_shortlist_merges_quantities_across_turns():
    state = {"candidates": ["P-0001"], "shortlist": [{"id": "P-0001", "quantity": 2}]}
    cmd = add_to_shortlist.func(product_id="P-0001", quantity=3, tool_call_id="c1", state=state)
    body = json.loads(cmd.update["messages"][0].content)
    assert body["status"] == "added" and body["quantity_in_shortlist"] == 5
    merged = add_shortlist_items(state["shortlist"], cmd.update["shortlist"])
    assert merged[0]["quantity"] == 5
    assert _msg_len(cmd) <= MAX_RESULT_CHARS


def test_view_shortlist_totals_and_cap():
    state = {"shortlist": [
        {"id": "P-0001", "name": "Hex Bolt", "quantity": 2},
        {"id": "P-0002", "name": "Washer", "quantity": 3},
    ]}
    out = view_shortlist.func(state=state)
    assert out["total_items"] == 2 and out["total_quantity"] == 5
    assert len(json.dumps(out)) <= MAX_RESULT_CHARS
    big = {"shortlist": [{"id": f"P-{i:04d}", "name": "A rather long product name here", "quantity": 1} for i in range(60)]}
    out = view_shortlist.func(state=big)
    assert len(json.dumps(out)) <= MAX_RESULT_CHARS and out.get("omitted_items", 0) > 0
