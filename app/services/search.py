"""Hybrid search: sentence-embedding similarity + keyword matching on name/code.

Score = SEM_WEIGHT * semantic + KW_WEIGHT * keyword + exact bonus + agreement bonus
capped at 1.0.

Auto-select when the best score clears AUTO_THRESHOLD and beats the runner-up
by at least MARGIN. Otherwise ask the user with the top 5.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from sentence_transformers import SentenceTransformer

from app.services.catalog_adapter import CatalogAPI, get_api

# -- scoring knobs (v2 after the one tuning change; v1 is in git history) ----
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SEM_WEIGHT = 0.65
KW_WEIGHT = 0.35
CODE_EXACT_BONUS = 0.30     # v2: exact SKU/code outranks exact name
NAME_EXACT_BONUS = 0.08
BOTH_BONUS = 0.10
AUTO_THRESHOLD = 0.72
MARGIN = 0.08
MIN_CANDIDATE_SCORE = 0.08
SEM_HIT = 0.35      # semantic counts as a "found" signal above this
KW_HIT = 0.50       # keyword counts as a "found" signal above this

_TOKEN = re.compile(r"[a-z0-9.]+")
_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def _norm_code(text: str) -> str:
    return _NON_ALNUM.sub("", text.lower())


def _tokens(text: str) -> set[str]:
    return set(_TOKEN.findall(text.lower()))


@dataclass
class Hit:
    row: dict[str, Any]
    score: float
    semantic: float
    keyword: float
    exact: bool


@dataclass
class SearchOutcome:
    status: str  # "auto_selected" | "needs_clarification" | "no_results"
    hits: list[Hit]
    question: str | None = None
    suggestions: list[str] | None = None

    @property
    def top(self) -> Hit | None:
        return self.hits[0] if self.hits else None


class HybridSearch:
    def __init__(self, api: CatalogAPI | None = None):
        self.api = api or get_api()
        self._rows = self.api.all_products()
        docs = [
            f'{r["name"]} {r["code"].strip()} {r["category"]} {r["description"]}'
            for r in self._rows
        ]
        self._model = SentenceTransformer(EMBEDDING_MODEL)
        self._matrix = self._model.encode(docs, normalize_embeddings=True, show_progress_bar=False)
        self._kw_docs = [
            {
                "name": r["name"].lower(),
                "code": _norm_code(r["code"]),
                "tokens": _tokens(f'{r["name"]} {r["code"]}'),
            }
            for r in self._rows
        ]

    # -- individual strategies -------------------------------------------

    def _semantic_scores(self, query: str) -> list[float]:
        qv = self._model.encode([query], normalize_embeddings=True, show_progress_bar=False)[0]
        return [float(x) for x in (self._matrix @ qv)]

    def _keyword_score(self, query: str, idx: int) -> tuple[float, str | None]:
        q = query.strip().lower()
        q_norm = _norm_code(query)
        q_tokens = _tokens(query)
        doc = self._kw_docs[idx]
        if not q_tokens and not q_norm:
            return 0.0, None

        if q_norm and q_norm == doc["code"]:
            return 1.0, "code"
        if q == doc["name"]:
            return 1.0, "name"

        sub = 0.0
        if q and q in doc["name"]:
            sub = 0.85
        if q_norm and len(q_norm) >= 3 and q_norm in doc["code"]:
            sub = max(sub, 0.85)
        coverage = len(q_tokens & doc["tokens"]) / len(q_tokens) if q_tokens else 0.0
        return max(sub, coverage), None

    # -- merge ------------------------------------------------------------

    def score(self, query: str) -> list[Hit]:
        sem = self._semantic_scores(query)
        hits: list[Hit] = []
        for idx, row in enumerate(self._rows):
            kw, exact = self._keyword_score(query, idx)
            s = sem[idx]
            score = SEM_WEIGHT * s + KW_WEIGHT * kw
            if exact == "code":
                score += CODE_EXACT_BONUS
            elif exact == "name":
                score += NAME_EXACT_BONUS
            elif s >= SEM_HIT and kw >= KW_HIT:
                score += BOTH_BONUS
            score = min(1.0, score)
            if score >= MIN_CANDIDATE_SCORE:
                hits.append(Hit(row=row, score=round(score, 4), semantic=round(s, 4), keyword=round(kw, 4), exact=bool(exact)))
        hits.sort(key=lambda h: (-h.score, -h.keyword, h.row["id"]))
        return hits

    def _suggestions(self, query: str) -> list[str]:
        names = [r["name"] for r in self._rows]
        codes = [r["code"].strip() for r in self._rows]
        cats = self.api.categories()
        close = difflib.get_close_matches(query.strip(), names + codes, n=3, cutoff=0.3)
        close_cats = difflib.get_close_matches(query.strip(), cats, n=3, cutoff=0.2)
        out = [f"Did you mean: {c}?" for c in close]
        out += [f"Browse category: {c}" for c in close_cats]
        if not out:
            out = [f"Browse category: {c}" for c in cats[:5]]
        return out

    def search(self, query: str, *, category: str | None = None, top_k: int = 5) -> SearchOutcome:
        query = (query or "").strip()
        if not query:
            return SearchOutcome(status="no_results", hits=[], suggestions=[f"Browse category: {c}" for c in self.api.categories()[:5]])

        hits = self.score(query)
        if category:
            want = category.strip().lower()
            hits = [h for h in hits if h.row["category"].strip().lower() == want]

        if not hits:
            return SearchOutcome(status="no_results", hits=[], suggestions=self._suggestions(query))

        top = hits[0]
        runner_up = hits[1].score if len(hits) > 1 else 0.0
        if top.score >= AUTO_THRESHOLD and (top.score - runner_up) >= MARGIN:
            return SearchOutcome(status="auto_selected", hits=hits[:1])

        options = hits[:top_k]
        question = (
            f'Found {len(options)} possible match{"es" if len(options) != 1 else ""} for "{query}". '
            "Which one did you mean?"
        )
        return SearchOutcome(status="needs_clarification", hits=options, question=question)


@lru_cache(maxsize=1)
def get_search() -> HybridSearch:
    return HybridSearch()
