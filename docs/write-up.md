# Write-up

## 1. How the scoring formula works

Every product is scored by two independent strategies and merged into one number capped at 1.0:

```
score = 0.65 * semantic + 0.35 * keyword + exact bonus + agreement bonus
```

- **Semantic** is cosine similarity between the query and a product document (name, code, category, description) embedded locally with `sentence-transformers/all-MiniLM-L6-v2`.
- **Keyword** is `1.0` for an exact code or display-name match, `0.85` for a substring of the name or normalised code, otherwise the share of query words present in name/code.
- **Exact bonus** is `+0.30` when the query equals the product's code/SKU and `+0.08` when it equals the display name.
- **Agreement bonus** is `+0.10` when both strategies independently found the product (semantic >= 0.35 and keyword >= 0.50) and it was not an exact match.
- A product needs at least `0.08` to be a candidate. Auto-select requires the top score >= `0.72` **and** a lead of >= `0.08` over the runner-up. Otherwise the top 5 are returned with `status: "needs_clarification"`; no candidates returns suggestions with `no_results`.

Why these choices: the semantic weight is larger because the eval is synonym-heavy (`wd40`, `hard hat`, `dynabolt`), but keyword keeps 0.35 so exact SKUs like `FST-HB-M12X50` are never lost in fuzzy meaning space. The exact bonus is the strongest signal a buyer can give. I weight code over name because a SKU is the system's unique identifier, while names repeat and legacy rows use brand names as display names.

The margin is there because a high score alone is not enough: `P-0001 Hex Bolt M12 x 50mm` and `P-0002 Hex Bolt M12 x 50mm HD` are near-twins, so a close top-two should ask rather than guess. The trade-off I accepted is **recall for precision**: only 8 of 20 eval queries auto-select; the other 12 ask the user. Asking is cheap; silently adding the wrong product is not.

When auto-select goes wrong: in v1 `TORQMAX` auto-selected `P-0042` at 0.8154, a legacy brand-listing row with no specification, instead of the real wrench `P-0043`. Both got keyword 1.0 (one by name, one by code) and the embedding preferred the shorter stub text. That is the general failure mode: a confident exact-looking match on a duplicate/stub row when the score and margin both clear their lines.

## 2. What I verified about CatalogService

`probes/verify_catalog.py` checks every claim in the kit README against the service. Findings:

- **`search(category=...)` ignores the category.** `search("cable", category="Electrical")` returned 13/13 rows from `Cables & Wiring`. The method filters `rows`, then calls `self._index.lookup()`, which ranks the full catalog. I handle this in `CatalogAPI.search` by filtering results myself instead of trusting the argument.
- **Two near-duplicate categories** exist: `Electrical` (5 rows) and `Electricals` (4 rows).
- **`P-0061 Gate Valve 50mm` is 3,808 characters** as JSON, so one raw row breaks the 2,000-character tool budget. The formatter drops/truncates the description first; identifiers and commercial fields survive.
- **Data hygiene:** `P-0011` has a trailing space in its code; `P-0053` and `0090012` have null price; `P-0008` has null stock; `0090012` and `0090013` do not follow the `P-xxxx` id format. The adapter strips code whitespace, formatting tolerates nulls, and validation uses catalog lookup rather than an id pattern.
- **`get_product` returns the live dict**: mutating a returned row mutated the catalog. The adapter returns deep copies.
- **`page_mode="legacy"`** snaps offsets to page boundaries (`offset=3, limit=2` overlaps page 1). We rely only on strict mode.
- `search_async` matches `search`, and the kit's keyword ranking really scores **10/20** on the eval.

None of these were patched in the kit; they are handled in `app/services/catalog_adapter.py` and `app/services/formatting.py`.

## 3. Eval numbers

Top-1 = the highest-ranked merged candidate is the expected product, whatever the status. Baseline (kit keyword): **10/20**.

| Run | Top-1 | Auto-selected (correct) | Failing queries |
|---|---|---|---|
| v1 | **16/20** | 7 (6) | `TORQMAX` (expected P-0043, got P-0042, auto-selected), `elcb`, `rust loosener can`, `dynabolt` |
| v2 (one tuning change) | **17/20** | 8 (8) | `elcb`, `rust loosener can`, `dynabolt` |

The one change: split the exact-match bonus from a single `+0.15` into code exact `+0.30` and name exact `+0.08`. That flipped `TORQMAX` from the legacy stub `P-0042` (0.8154 in v1) to the real wrench `P-0043` (0.8449 vs 0.7454 in v2) and removed v1's only wrong auto-select. The three remaining failures score far below the auto-select threshold (`elcb` 0.234, `rust loosener can` 0.188, `dynabolt` 0.161) so they go to clarification rather than guessing. `elcb`'s expected product (RCCB) is option #2; the expected product for the other two is not in the top 5. So we beat 10/20 (17/20), and the named failures make clear what improved and what did not.

## 4. What stops add_to_shortlist using an invented product_id?

**The tool schema alone stops nothing.** The LLM can emit any string as `product_id`; only our prompt says to use ids from tool results. Three guards narrow the hole: (a) `add_to_shortlist` requires the id to be in `state["candidates"]` — the ids returned by the latest `search_products` or `get_product_details` — and returns `unknown_product` otherwise; (b) the id must resolve in the catalog, so `P-9999` is rejected; (c) `candidates` is cleared/rewritten by each search, so old or invented ids expire.

The hole is not fully plugged. If `add_to_shortlist` is called before any search, `candidates` is empty for that fresh session and the membership check is skipped, leaving only the catalog check — a real but unintended id would be accepted. And validation only checks **provenance, not intent**: the model can still pick the wrong one of the five valid candidates, or pass a valid id it saw earlier. A stricter design would persist all seen ids per session, require a candidate match always, and log mismatches. The batch demo showed this boundary in practice: the model searched both products before adding, the second search replaced `candidates`, the first `add_to_shortlist` was rejected with `unknown_product`, and the agent recovered by re-searching and then added both correctly.

## 5. One thing I would improve with more time

Improve semantic coverage for trade and brand names. All three remaining misses are pure semantic misses (`dynabolt` -> Anchor Bolt, `rust loosener can` -> WD-40, `elcb` -> RCCB); MiniLM scores them below 0.36 similarity. I would add a small domain synonym/alias expansion (or try a stronger retrieval model) and measure on a larger labelled set than 20 queries, then recalibrate the auto-select threshold against auto-select precision rather than only top-1 accuracy. The goal is fewer clarification round-trips without increasing wrong auto-selects.
