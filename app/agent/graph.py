"""Assemble the agent with create_agent (langchain.agents)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from langchain.agents import create_agent

from app.agent.middleware import ShortlistContextMiddleware
from app.agent.prompts import SYSTEM_PROMPT
from app.state import AgentState
from app.tools import ALL_TOOLS


def load_env() -> None:
    """Load KEY=VALUE lines from the project .env without extra dependencies."""
    env_file = Path(__file__).resolve().parents[2] / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_model() -> Any:
    """Chat model from environment (.env): OPENAI_API_KEY, OPENAI_BASE_URL, AGENT_MODEL."""
    load_env()
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=os.getenv("AGENT_MODEL", "gpt-4o-mini"),
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        max_retries=5,  # free tiers answer 429 when tokens-per-minute run out
    )


def initial_session_state() -> dict[str, Any]:
    """Seed custom channels on the first turn so reducers always run.

    LangGraph stores the first write to an unseen channel verbatim, bypassing
    the reducer; seeding empty values makes every later update go through
    add_shortlist_items.
    """
    return {"selected_product": None, "shortlist": [], "candidates": []}


def build_agent(model: Any = None, checkpointer: Any = None):
    return create_agent(
        model or get_model(),
        tools=ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        middleware=[ShortlistContextMiddleware()],
        state_schema=AgentState,
        checkpointer=checkpointer,
    )
