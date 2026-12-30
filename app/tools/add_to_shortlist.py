"""add_to_shortlist: validate quantity and product id, then update shortlist."""
from __future__ import annotations

import json
from typing import Annotated, Any

from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from app.services.catalog_adapter import ProductNotFound, get_api
from app.services.formatting import fit
from app.state import add_shortlist_items


def _err(tool_call_id: str, message: str, **extra: Any) -> Command:
    payload = fit({"status": "error", "message": message, **extra})
    return Command(update={
        "messages": [
            ToolMessage(
                content=json.dumps(payload, ensure_ascii=False),
                tool_call_id=tool_call_id,
                name="add_to_shortlist",
            )
        ]
    })


@tool
def add_to_shortlist(
    product_id: str,
    quantity: int = 1,
    replace: bool = False,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
    state: Annotated[dict[str, Any], InjectedState] = None,
) -> Command:
    """Add a product returned by an earlier search or product-details call.

    quantity must be a positive whole number. Set replace=True only when the
    user explicitly asks to clear the shortlist first.
    """
    state = state or {}
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
        return _err(
            tool_call_id,
            f"Invalid quantity {quantity!r}. Quantity must be a whole number of 1 or more. Ask the user how many they want.",
            status="invalid_quantity",
        )

    product_id = (product_id or "").strip()
    candidates: list[str] = list(state.get("candidates") or [])
    if product_id not in candidates:
        if candidates:
            message = (
                f'Product id "{product_id}" has not been returned by a search in this conversation, '
                f'so it cannot be added. Choose one of: {", ".join(candidates)} or search again.'
            )
        else:
            message = f'Product id "{product_id}" has not been returned by a search yet. Search for the product first.'
        return _err(tool_call_id, message, status="unknown_product")

    try:
        row = get_api().get_product(product_id)
    except ProductNotFound:
        return _err(
            tool_call_id,
            f'I could not find a product with id "{product_id}" in the catalog. Search for the product first.',
            status="not_found",
        )

    item = {
        "id": row["id"],
        "code": row["code"].strip(),
        "name": row["name"],
        "uom": row["uom"],
        "price": row["price"],
        "quantity": quantity,
    }
    signal: Any = {"replace": bool(replace), "items": [item]}
    merged = add_shortlist_items(state.get("shortlist"), signal)
    total_for_item = next(i["quantity"] for i in merged if i["id"] == product_id)

    payload = fit({
        "status": "added",
        "item": item,
        "quantity_in_shortlist": total_for_item,
        "shortlist_items": len(merged),
        "message": f'{row["name"]} ({product_id}) x{total_for_item} is in the shortlist.',
    })
    return Command(update={
        "shortlist": signal,
        "messages": [
            ToolMessage(
                content=json.dumps(payload, ensure_ascii=False),
                tool_call_id=tool_call_id,
                name="add_to_shortlist",
            )
        ],
    })
