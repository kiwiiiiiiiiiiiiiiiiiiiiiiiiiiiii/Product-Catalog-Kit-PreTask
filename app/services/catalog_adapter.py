"""Defensive, read-only adapter over the supplied CatalogService.

Two kit quirks are handled here so the rest of the app never trips over them:
  1. search(category=...) ignores the category -> filter results ourselves.
  2. returned rows are live dicts -> always return deep copies.
"""
from __future__ import annotations

import asyncio
import copy
from functools import lru_cache
from typing import Any

from catalog import CatalogService, ProductNotFound

__all__ = ["CatalogAPI", "ProductNotFound", "get_api"]


class CatalogAPI:
    def __init__(self, service: CatalogService | None = None):
        self._svc = service or CatalogService()

    def all_products(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._svc.all_products())

    def get_product(self, product_id: str) -> dict[str, Any]:
        return copy.deepcopy(self._svc.get_product(product_id))

    async def get_product_async(self, product_id: str) -> dict[str, Any]:
        return await asyncio.to_thread(self.get_product, product_id)

    def categories(self) -> list[str]:
        return self._svc.list_categories()

    def search(self, query: str, *, category: str | None = None, limit: int = 10) -> list[dict[str, Any]]:
        # Do not trust svc.search(category=...): filter after ranking ourselves.
        rows = copy.deepcopy(self._svc.search(query, limit=1000))
        if category:
            want = category.strip().lower()
            rows = [r for r in rows if r["category"].strip().lower() == want]
        return rows[:limit]


@lru_cache(maxsize=1)
def get_api() -> CatalogAPI:
    return CatalogAPI()
