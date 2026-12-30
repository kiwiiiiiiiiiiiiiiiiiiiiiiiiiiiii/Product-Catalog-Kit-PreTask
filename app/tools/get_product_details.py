"""get_product_details: genuinely async lookup of one product by id."""
from __future__ import annotations

import json
from typing import Annotated, Any

from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from app.services.catalog_adapter import ProductNotFound, get_api
from app.services.formatting import fit, product_details


@tool
async def get_product_details(
    product_id: str,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
    state: Annotated[dict[str, Any], InjectedState] = None,
) -> Command:
    """Fetch full details for one product by its id (e.g. "P-0001").

    Use after the user picks an option from a clarification question.
    """
    try:
        row = await get_api().get_product_async(product_id.strip())
    except ProductNotFound:
        payload = fit({
            "status": "not_found",
            "message": f'I could not find a product with id "{product_id}" in the catalog. Please check the id or search again.',
        })
        return Command(update={
            "messages": [
                ToolMessage(
                    content=json.dumps(payload, ensure_ascii=False),
                    tool_call_id=tool_call_id,
                    name="get_product_details",
                )
            ]
        })

    details = product_details(row)
    candidates: list[str] = list((state or {}).get("candidates") or [])
    if row["id"] not in candidates:
        candidates.append(row["id"])
    payload = {
        "status": "ok",
        "product": details,
        "message": f'Selected {row["name"]} ({row["id"]}). Ask the user for a quantity if not already given, then call add_to_shortlist.',
    }
    return Command(update={
        "selected_product": details,
        "candidates": candidates,
        "messages": [
            ToolMessage(
                content=json.dumps(fit(payload), ensure_ascii=False),
                tool_call_id=tool_call_id,
                name="get_product_details",
            )
        ],
    })
