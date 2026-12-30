from app.state import add_shortlist_items


def test_append_from_empty():
    assert add_shortlist_items(None, [{"id": "P-0001", "quantity": 2}]) == [{"id": "P-0001", "quantity": 2}]


def test_sums_quantity_for_same_id():
    cur = [{"id": "P-0001", "quantity": 2, "name": "Hex Bolt"}]
    out = add_shortlist_items(cur, [{"id": "P-0001", "quantity": 3}])
    assert len(out) == 1 and out[0]["quantity"] == 5


def test_appends_new_ids_and_keeps_existing():
    cur = [{"id": "P-0001", "quantity": 2}]
    out = add_shortlist_items(cur, [{"id": "P-0002", "quantity": 1}, {"id": "P-0001", "quantity": 1}])
    assert [(i["id"], i["quantity"]) for i in out] == [("P-0001", 3), ("P-0002", 1)]


def test_replace_clears_then_adds():
    cur = [{"id": "P-0001", "quantity": 2}, {"id": "P-0002", "quantity": 1}]
    out = add_shortlist_items(cur, {"replace": True, "items": [{"id": "P-0003", "quantity": 4}]})
    assert out == [{"id": "P-0003", "quantity": 4}]


def test_replace_with_empty_clears():
    assert add_shortlist_items([{"id": "P-0001", "quantity": 1}], {"replace": True, "items": []}) == []


def test_none_leaves_list_untouched_copy():
    cur = [{"id": "P-0001", "quantity": 2}]
    out = add_shortlist_items(cur, None)
    assert out == cur and out is not cur


def test_single_dict_is_accepted():
    assert add_shortlist_items([], {"id": "P-0005", "quantity": 10}) == [{"id": "P-0005", "quantity": 10}]
