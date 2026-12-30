"""Interactive REPL for the catalog agent.

Usage: python -m app.cli
Reads OPENAI_API_KEY, OPENAI_BASE_URL, AGENT_MODEL from .env or the environment.
"""
from __future__ import annotations

import asyncio
import json
import sys

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.graph import build_agent, initial_session_state


async def run() -> int:
    # Windows consoles default to cp1252; model replies can contain Unicode spaces.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    agent = build_agent(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "cli"}}
    history: list = []
    print("Product catalog agent. Type 'exit' to quit.\n")
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not user:
            continue
        if user.lower() in {"exit", "quit"}:
            return 0

        turn_input: dict = {"messages": [{"role": "user", "content": user}]}
        if not history:
            turn_input.update(initial_session_state())
        result = await agent.ainvoke(turn_input, config=config)
        messages = result["messages"]
        for msg in messages[len(history):]:
            if isinstance(msg, AIMessage):
                for call in msg.tool_calls or []:
                    print(f"  -> tool {call['name']}({json.dumps(call['args'], ensure_ascii=False)})")
                if msg.content:
                    print(f"Agent: {msg.content}")
            elif isinstance(msg, ToolMessage):
                text = msg.content if isinstance(msg.content, str) else json.dumps(msg.content, ensure_ascii=False)
                print(f"  <- {msg.name}: {text[:300]}{'...' if len(text) > 300 else ''}")
        history = messages
        print()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run()))
