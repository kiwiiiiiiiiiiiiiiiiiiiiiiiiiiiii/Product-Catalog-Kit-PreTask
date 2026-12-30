"""Agent state and the shortlist reducer."""
from __future__ import annotations

from typing import Annotated, Any, Optional, TypedDict

from langgraph.graph.message import add_messages


def add_shortlist_items(
    current: Optional[list[dict[str, Any]]],
    new: Optional[Any],
) -> list[dict[str, Any]]:
    """Append shortlist items; sum quantities when the same id repeats.

    ``new`` may be:
      - a list of items
      - a single item dict
      - a replace signal ``{"replace": True, "items": [...]}`` (clears first)
    """
    if new is None:
        return [dict(i) for i in (current or [])]

    replace = False
    items: Any = new
    if isinstance(new, dict) and "items" in new:
        replace = bool(new.get("replace", False))
        items = new.get("items") or []
    if isinstance(items, dict):
        items = [items]

    result = [] if replace else [dict(i) for i in (current or [])]
    by_id = {i["id"]: i for i in result}
    for item in items:
        pid = item["id"]
        qty = max(1, int(item.get("quantity", 1)))
        if pid in by_id:
            by_id[pid]["quantity"] = int(by_id[pid].get("quantity", 1)) + qty
        else:
            entry = {**item, "id": pid, "quantity": qty}
            result.append(entry)
            by_id[pid] = entry
    return result


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    selected_product: Optional[dict[str, Any]]
    shortlist: Annotated[Optional[list[dict[str, Any]]], add_shortlist_items]
    # Ids returned by search/details in this session, so clarification picks
    # resolve to real ids and add_to_shortlist rejects ids search never returned.
    candidates: Optional[list[str]]
