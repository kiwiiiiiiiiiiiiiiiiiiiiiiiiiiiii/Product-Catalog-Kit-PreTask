"""view_shortlist: read the shortlist from state without changing it."""
from __future__ import annotations

from typing import Annotated, Any

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from app.services.formatting import MAX_RESULT_CHARS, fit, json_len


@tool
def view_shortlist(state: Annotated[dict[str, Any], InjectedState] = None) -> dict[str, Any]:
    """Show the current shortlist with merged quantities and totals."""
    items = list((state or {}).get("shortlist") or [])
    if not items:
        return fit({"status": "empty", "items": [], "message": "The shortlist is empty. Search for a product to add one."})

    total_qty = sum(int(i.get("quantity", 1)) for i in items)
    shown = list(items)
    payload: dict[str, Any] = {"status": "ok", "items": shown, "total_items": len(shown), "total_quantity": total_qty}
    # Trim from the end only if the list would break the result budget.
    while shown and json_len({**payload, "message": "Showing the first items of the shortlist."}) > MAX_RESULT_CHARS:
        shown.pop()
    payload["items"] = shown
    if len(shown) < len(items):
        payload["omitted_items"] = len(items) - len(shown)
        payload["message"] = f"Showing {len(shown)} of {len(items)} shortlist items; ask the user to narrow the list."
    else:
        payload["message"] = f"Shortlist has {len(shown)} product line(s), {total_qty} unit(s) in total."
    return fit(payload)
