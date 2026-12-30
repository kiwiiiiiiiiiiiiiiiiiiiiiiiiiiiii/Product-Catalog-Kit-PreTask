# Write-up

## 1. How the scoring formula works

I score every product with two signals and combine them into one score capped at 1.0:

```
score = 0.65 * semantic + 0.35 * keyword + exact bonus + agreement bonus
```

- **Semantic:** cosine similarity between the query and the product text (name, code, category, description). I embed both locally with `sentence-transformers/all-MiniLM-L6-v2`.
- **Keyword:** 1.0 if the query matches the code or display name exactly, 0.85 if it is a substring of the name or normalised code, otherwise the share of query words that appear in the name/code.
- **Exact bonus:** +0.30 when the query equals the product code/SKU, +0.08 when it equals the display name.
- **Agreement bonus:** +0.10 when both semantic and keyword found the product (semantic >= 0.35 and keyword >= 0.50) and it was not an exact match.

A product needs at least 0.08 to become a candidate. I only auto-select if the top score is >= 0.72 and it leads the second product by >= 0.08. If not, I show the top 5 and ask which one. If nothing matches, I return suggestions.

Why I set it this way: the eval has a lot of synonym queries like `wd40`, `hard hat`, `dynabolt`, so semantic needs the bigger weight. But I still keep 0.35 for keyword so exact SKUs like `FST-HB-M12X50` do not get lost. I weight code higher than name because the SKU is the unique identifier, while names repeat and some legacy rows use brand names as product names.

The margin is there because a high score alone is not enough. `P-0001 Hex Bolt M12 x 50mm` and `P-0002 Hex Bolt M12 x 50mm HD` are almost the same, so if the top two are close I should ask instead of guessing. The downside is I only auto-select 8 out of 20 eval queries, the rest go to clarification. That is fine for me: asking one question is cheap, adding the wrong item is not.

When auto-select goes wrong: in v1, `TORQMAX` auto-selected `P-0042` at 0.8154. That is a legacy brand row with no spec, not the actual wrench `P-0043`. Both got keyword 1.0, one from name and one from code, and the embedding liked the shorter stub text more. So the general failure is when a duplicate or stub row gets a confident-looking exact match and clears both the score and margin.

## 2. What I verified about CatalogService

`probes/verify_catalog.py` checks every claim in the kit README against the service. What I found:

- **`search(category=...)` ignores the category.** I called `search("cable", category="Electrical")` and got 13/13 rows from `Cables & Wiring`. It filters `rows`, then calls `self._index.lookup()`, which ranks the full catalog. So I do not trust that argument. `CatalogAPI.search` filters the results again after ranking.
- **Two near-duplicate categories:** `Electrical` (5 rows) and `Electricals` (4 rows).
- **`P-0061 Gate Valve 50mm` is 3,808 characters as JSON.** One raw row can break the 2,000-character tool budget. The formatter drops or truncates the description first, so IDs and commercial fields survive.
- **Data hygiene:** `P-0011` has a trailing space in its code; `P-0053` and `0090012` have null price; `P-0008` has null stock; `0090012` and `0090013` do not follow the `P-xxxx` ID format. The adapter strips code whitespace, formatting handles nulls, and validation uses catalog lookup instead of an ID pattern.
- **`get_product` returns the live dict.** Mutating the returned row mutated the catalog. The adapter returns deep copies.
- **`page_mode="legacy"` snaps offsets to page boundaries.** For `offset=3, limit=2` it overlaps page 1. I only use strict mode.
- `search_async` matches `search`, and the kit keyword ranking really scores **10/20** on the eval.

I did not patch any of these in the kit. They are handled in `app/services/catalog_adapter.py` and `app/services/formatting.py`.

## 3. Eval numbers

Top-1 means the highest-ranked candidate is the expected product, whatever the status. Kit keyword baseline: **10/20**.

| Run | Top-1 | Auto-selected (correct) | Failing queries |
|---|---|---|---|
| v1 | **16/20** | 7 (6) | `TORQMAX` (expected P-0043, got P-0042, auto-selected), `elcb`, `rust loosener can`, `dynabolt` |
| v2 (one tuning change) | **17/20** | 8 (8) | `elcb`, `rust loosener can`, `dynabolt` |

The one change: I split the exact-match bonus from a single `+0.15` into code exact `+0.30` and name exact `+0.08`. That flipped `TORQMAX` from the legacy stub `P-0042` (0.8154 in v1) to the real wrench `P-0043` (0.8449 vs 0.7454 in v2) and removed v1's only wrong auto-select.

The three remaining misses score 0.234, 0.188 and 0.161, all far below the 0.72 auto-select threshold, so they go to clarification instead of guessing. For `elcb`, the expected product (RCCB) is option #2. For the other two, the expected product is not even in the top 5. So the score went from 10/20 to 17/20, and the named failures make clear what improved and what did not.

## 4. What stops add_to_shortlist using an invented product_id?

**The tool schema alone stops nothing.** The LLM can emit any string as `product_id`; only the prompt says to use IDs from tool results. I added checks to narrow that hole:

- `add_to_shortlist` requires the ID to be in `state["candidates"]` and returns `unknown_product` otherwise. `candidates` starts empty and only grows from IDs actually returned by `search_products` or `get_product_details` in this session. So a fresh session rejects every add until a search runs.
- Later searches add to the list instead of replacing it. That is why a batch like "5 of A and 3 of B" works after both searches.
- The ID must also resolve in the catalog, so a made-up ID fails even if it somehow gets past the candidate check.
- When validation fails, `add_to_shortlist` returns a tool error with no shortlist update, so the bad ID never reaches the reducer or the state.

What is still not solved is **intent, not source**. The model can still pick the wrong one of the valid IDs that search returned, or pass a valid ID the user saw earlier in the conversation. The tool can prove the ID came from a search; it cannot prove the model picked the right row. Catching that needs a confirmation step before adding, or logging and auditing mismatches.

## 5. One thing I would improve with more time

I would improve semantic coverage for trade and brand names. All three remaining misses are pure semantic misses (`dynabolt` -> Anchor Bolt, `rust loosener can` -> WD-40, `elcb` -> RCCB); MiniLM scores them below 0.36 similarity. I would add a small domain synonym/alias list, or try a stronger retrieval model, and measure on a bigger labelled set than 20 queries. Then I would recalibrate the auto-select threshold based on auto-select precision, not just top-1 accuracy. The goal is fewer clarification rounds without increasing wrong auto-selects.
