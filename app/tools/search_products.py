"""search_products: hybrid search that owns the clarification question."""
from __future__ import annotations

import json
from typing import Annotated, Any

from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from app.services.formatting import brief_product, fit, product_details
from app.services.search import get_search


def _reply(tool_call_id: str, payload: dict[str, Any], state_update: dict[str, Any] | None = None) -> Command:
    payload = fit(payload)
    update: dict[str, Any] = {
        "messages": [
            ToolMessage(
                content=json.dumps(payload, ensure_ascii=False),
                tool_call_id=tool_call_id,
                name="search_products",
            )
        ]
    }
    if state_update:
        update.update(state_update)
    return Command(update=update)


def _remember(state: dict[str, Any] | None, ids: list[str]) -> list[str]:
    """Keep every id seen this session so batch searches do not evict each other."""
    seen = list((state or {}).get("candidates") or [])
    for pid in ids:
        if pid not in seen:
            seen.append(pid)
    return seen


@tool
def search_products(
    query: str,
    category: str = "",
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
    state: Annotated[dict[str, Any], InjectedState] = None,
) -> Command:
    """Search the product catalog by free-text query (optional category).

    Returns status "auto_selected" with the chosen product, "needs_clarification"
    with a question and up to 5 options, or "no_results" with suggestions.
    """
    outcome = get_search().search(query, category=category or None)

    if outcome.status == "auto_selected":
        row = outcome.top.row
        payload = {
            "status": "auto_selected",
            "product": product_details(row),
            "score": outcome.top.score,
            "message": f'High-confidence match: {row["name"]} ({row["id"]}). It has been selected. Ask the user for a quantity if they did not give one, then call add_to_shortlist.',
        }
        return _reply(
            tool_call_id,
            payload,
            {"selected_product": product_details(row), "candidates": _remember(state, [row["id"]])},
        )

    if outcome.status == "needs_clarification":
        options = [brief_product(h.row) for h in outcome.hits]
        payload = {
            "status": "needs_clarification",
            "question": outcome.question,
            "options": options,
            "message": "Present the question and these options to the user exactly as returned. Do not add your own questions. When the user picks one, call get_product_details with its id.",
        }
        return _reply(tool_call_id, payload, {"candidates": _remember(state, [o["id"] for o in options])})

    payload = {
        "status": "no_results",
        "message": f'No products matched "{query}". Tell the user and offer these alternatives.',
        "suggestions": outcome.suggestions or [],
    }
    return _reply(tool_call_id, payload, {"candidates": _remember(state, [])})
