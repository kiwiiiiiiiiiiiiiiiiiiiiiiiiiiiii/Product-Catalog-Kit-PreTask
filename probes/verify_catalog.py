"""Probe the supplied CatalogService against its documented signature.

Run: .venv\\Scripts\\python.exe probes\\verify_catalog.py
Findings here are evidence for write-up Q2, not fixes to the kit.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from catalog import CatalogService, ProductNotFound  # noqa: E402

svc = CatalogService()
rows = svc.all_products()


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{'PASS' if ok else 'FINDING'}] {name}" + (f" -- {detail}" if detail else ""))


# 1. Shape of the data the kit advertises
check("63 products, 10 categories", len(rows) == 63 and len(svc.list_categories()) == 10,
      f"{len(rows)} rows, {len(svc.list_categories())} categories")

# 2. get_product contract
row = svc.get_product("P-0001")
check("get_product returns a known id", row["id"] == "P-0001")
try:
    svc.get_product("P-9999")
    check("get_product raises ProductNotFound", False, "no exception raised")
except ProductNotFound:
    check("get_product raises ProductNotFound", True)

# 3. Does the category filter actually filter?
res = svc.search("cable", category="Electrical", limit=100)
bad = [r for r in res if r["category"] != "Electrical"]
check("search(category=...) only returns that category", not bad,
      f"{len(bad)}/{len(res)} rows came from other categories, e.g. {bad[0]['id']} ({bad[0]['category']})" if bad else "")

# 4. Category strings are clean?
cats = svc.list_categories()
check("categories are clean", not ("Electrical" in cats and "Electricals" in cats),
      f"both 'Electrical' ({sum(r['category'] == 'Electrical' for r in rows)}) and "
      f"'Electricals' ({sum(r['category'] == 'Electricals' for r in rows)}) exist")

# 5. Rows that exceed the 2000-char tool result budget on their own
big = [(r["id"], len(json.dumps(r))) for r in rows if len(json.dumps(r)) > 2000]
check("every row fits 2000 chars", not big, str(big))

# 6. Data hygiene
dirty_codes = [r["id"] for r in rows if r["code"] != r["code"].strip()]
null_prices = [r["id"] for r in rows if r["price"] is None]
null_stock = [r["id"] for r in rows if r["stock"] is None]
odd_ids = [r["id"] for r in rows if not r["id"].startswith("P-")]
check("codes have no surrounding whitespace", not dirty_codes, str(dirty_codes))
check("prices are present", not null_prices, str(null_prices))
check("stock is present", not null_stock, str(null_stock))
check("ids follow P-xxxx", not odd_ids, str(odd_ids))

# 7. Returned rows are live dicts (mutation leaks into the service)
before = row["name"]
row["name"] = "MUTATED"
leaked = svc.get_product("P-0001")["name"] == "MUTATED"
row["name"] = before
check("get_product returns a copy", not leaked, "mutating a returned row mutates the catalog")

# 8. Async variant matches sync
async def _async_check() -> bool:
    a = await svc.search_async("hex bolt", limit=5)
    b = svc.search("hex bolt", limit=5)
    return [r["id"] for r in a] == [r["id"] for r in b]

check("search_async matches search", asyncio.run(_async_check()),
      f"coroutine function={inspect.iscoroutinefunction(svc.search_async)}")

# 9. Pagination modes
strict = CatalogService(page_mode="strict")
legacy = CatalogService(page_mode="legacy")
s = [r["id"] for r in strict.search("cable", limit=2, offset=3)]
l = [r["id"] for r in legacy.search("cable", limit=2, offset=3)]
check("legacy pagination honours arbitrary offset", s == l,
      f"strict offset=3 -> {s}, legacy offset=3 -> {l} (legacy snaps to page boundaries)")

# 10. Baseline top-1 on the fixed eval set
queries = json.loads((ROOT / "eval" / "queries.json").read_text(encoding="utf-8"))
hits = 0
fails = []
for q in queries:
    got = svc.search(q["query"], limit=10)
    top = got[0]["id"] if got else None
    if top == q["expected_id"]:
        hits += 1
    else:
        fails.append(q["query"])
check("baseline keyword top-1 == 10/20", hits == 10, f"{hits}/20; misses: {fails}")
