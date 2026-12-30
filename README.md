# Product Catalog Research Agent

A LangChain `create_agent` agent that searches an industrial/electrical product
catalog with hybrid semantic + keyword search, asks before guessing when a query
is ambiguous, and keeps a quantity-merged shortlist across turns.

The starter kit (`catalog/`, `data/products.json`, `eval/queries.json`) is
included unmodified.

## Setup

Requires Python 3.10+ (tested on 3.12, Windows).

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

First run downloads the `sentence-transformers/all-MiniLM-L6-v2` embedding
model (~80 MB) from Hugging Face and caches it locally.

Create `.env` (git-ignored) with an OpenAI-compatible chat model. The demo transcripts were recorded with Groq's free tier:

```env
OPENAI_API_KEY=gsk_...
OPENAI_BASE_URL=https://api.groq.com/openai/v1
AGENT_MODEL=openai/gpt-oss-20b
```

`openai/gpt-oss-120b` also works if your quota allows. Free tiers enforce
requests-per-minute/day limits; on a `429` wait for the reset or switch
`AGENT_MODEL`. The client also retries transient `429`s automatically.

## Run

```powershell
# 1. Unit + offline agent wiring tests (no API key needed)
.venv\Scripts\python.exe -m pytest -q tests

# 2. Verify the starter-kit CatalogService findings (write-up Q2)
.venv\Scripts\python.exe probes\verify_catalog.py

# 3. Evaluate hybrid search: 20 queries, top-1 accuracy, named failures
.venv\Scripts\python.exe eval\run_eval.py v2

# 4. Interactive agent
.venv\Scripts\python.exe -m app.cli
```

## Repo layout

```text
catalog/                 starter-kit service (untouched)
data/products.json       starter-kit catalog (untouched)
probes/verify_catalog.py checks what CatalogService really does
app/
  state.py               AgentState + add_shortlist_items reducer
  services/
    catalog_adapter.py   defensive copy/filter wrapper over CatalogService
    search.py            hybrid search (MiniLM embeddings + keyword + scoring)
    formatting.py        2,000-char result budget
  tools/
    search_products.py        three return behaviours, owns the question
    get_product_details.py    async lookup, ProductNotFound handled
    add_to_shortlist.py       validates quantity + product id, reducer signal
    view_shortlist.py         totals, merged quantities, capped output
  agent/
    prompts.py           system prompt
    middleware.py        injects live shortlist into every model call
    graph.py             create_agent(...) assembly
  cli.py                 interactive REPL
eval/run_eval.py         scoring eval; results_v1.json / results_v2.json
tests/                   reducer, scoring, formatting, tools, offline agent
docs/write-up.md         one-to-two page write-up
demo/                    transcripts / recordings
```

## Demo transcripts

Recorded with Groq `openai/gpt-oss-120b` through `python -m app.cli`:

- `demo/01_ambiguous_search.md` — ambiguous search -> clarification -> selection -> quantity
- `demo/02_state_shortlist_merge.md` — adds across turns, quantities merge (2 + 3 = 5), view shortlist
- `demo/03_error_invalid_quantity.md` — invalid quantity and unknown product id handled gracefully
- `demo/04_bonus_batch_add.md` — bonus: 5 of A and 3 of B in one turn

## Results

- Kit keyword baseline: **10/20**
- Hybrid v1: **16/20** (auto-selected 7, 6 correct) — fails `TORQMAX`, `elcb`, `rust loosener can`, `dynabolt`
- Hybrid v2 (exact code bonus 0.30 vs exact name bonus 0.08): **17/20** (auto-selected 8, 8 correct) — fails `elcb`, `rust loosener can`, `dynabolt`

## Version note

`langgraph==1.0.3` is pinned together with `langgraph-prebuilt==1.0.2`.
A newer `langgraph-prebuilt` (1.0.13) imports `ExecutionInfo` from
`langgraph.runtime`, which does not exist in `langgraph 1.0.3`, so importing
`langchain.agents.create_agent` fails. The pin keeps the required versions
importable.

## Write-up

See [docs/write-up.md](docs/write-up.md).
