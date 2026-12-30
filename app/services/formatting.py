"""Keep every tool result inside the 2,000-character budget.

Strategy: identifiers and commercial fields (id, code, name, category, price,
uom, stock) always survive; the long free-text description is cut first.
"""
from __future__ import annotations

import copy
import json
from typing import Any

MAX_RESULT_CHARS = 2000
DEFAULT_DESC_CHARS = 140


def json_len(obj: Any) -> int:
    return len(json.dumps(obj, ensure_ascii=False, default=str))


def brief_product(row: dict[str, Any]) -> dict[str, Any]:
    """Compact row for lists/clarification: no description."""
    return {
        "id": row["id"],
        "code": row["code"].strip(),
        "name": row["name"],
        "category": row["category"],
        "price": row.get("price"),
        "currency": row.get("currency"),
        "uom": row.get("uom"),
        "stock": row.get("stock"),
    }


def product_details(row: dict[str, Any], desc_chars: int = DEFAULT_DESC_CHARS) -> dict[str, Any]:
    out = brief_product(row)
    desc = (row.get("description") or "").strip()
    out["description"] = desc if len(desc) <= desc_chars else desc[: desc_chars - 1].rstrip() + "…"
    return out


def fit(payload: dict[str, Any], cap: int = MAX_RESULT_CHARS) -> dict[str, Any]:
    """Return a payload guaranteed to serialise within ``cap`` characters."""
    out = copy.deepcopy(payload)
    if json_len(out) <= cap:
        return out

    def strip_descriptions(node: Any) -> None:
        if isinstance(node, dict):
            node.pop("description", None)
            for value in node.values():
                strip_descriptions(value)
        elif isinstance(node, list):
            for value in node:
                strip_descriptions(value)

    strip_descriptions(out)
    if json_len(out) <= cap:
        return out
    if isinstance(out.get("message"), str):
        overflow = json_len(out) - cap
        out["message"] = out["message"][: max(0, len(out["message"]) - overflow - 2)].rstrip() + "…"
    if json_len(out) > cap:
        raise ValueError(f"payload still exceeds {cap} chars after shrinking: {json_len(out)}")
    return out
