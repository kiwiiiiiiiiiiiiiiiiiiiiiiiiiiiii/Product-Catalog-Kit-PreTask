"""Interactive REPL for the catalog agent.

Usage: python -m app.cli
Reads OPENAI_API_KEY, OPENAI_BASE_URL, AGENT_MODEL from .env or the environment.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

from app.agent.graph import build_agent, initial_session_state

console = Console()


def _display_args(args: dict) -> str:
    """Show only real tool args; some models emit an empty-string key for no-arg tools."""
    return json.dumps({key: value for key, value in args.items() if key}, ensure_ascii=False)


async def run() -> int:
    # Windows consoles default to cp1252; keep output UTF-8 even when piped.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    # Keep long tool traces on one line when captured to a transcript file.
    console.soft_wrap = not console.is_terminal

    agent = build_agent(checkpointer=InMemorySaver())
    model_name = os.getenv("AGENT_MODEL", "gpt-4o-mini")
    config = {"configurable": {"thread_id": "cli"}}
    history: list = []

    console.print(
        Panel.fit(
            "[bold cyan]Product Catalog Agent[/bold cyan]\n"
            "[dim]Hybrid search · quantity-merged shortlist · multi-turn memory[/dim]",
            border_style="cyan",
            padding=(0, 2),
        )
    )
    console.print(
        f"[dim]Model[/dim] [bold]{model_name}[/bold]  ·  "
        "[dim]Type[/dim] [bold]exit[/bold] [dim]to quit[/dim]\n"
    )

    while True:
        try:
            user = Prompt.ask("[bold green]You[/bold green]").strip()
        except (EOFError, KeyboardInterrupt):
            console.print()
            return 0
        if not console.is_terminal:
            console.print()
        if not user:
            continue
        if user.lower() in {"exit", "quit"}:
            return 0

        turn_input: dict = {"messages": [{"role": "user", "content": user}]}
        if not history:
            turn_input.update(initial_session_state())

        if console.is_terminal:
            with console.status("[cyan]Thinking…[/cyan]", spinner="dots"):
                result = await agent.ainvoke(turn_input, config=config)
        else:
            result = await agent.ainvoke(turn_input, config=config)

        messages = result["messages"]
        for msg in messages[len(history):]:
            if isinstance(msg, AIMessage):
                for call in msg.tool_calls or []:
                    console.print(Text(f"  → tool {call['name']}({_display_args(call['args'])})", style="magenta"))
                if msg.content:
                    if console.is_terminal:
                        console.print(Markdown(msg.content))
                    else:
                        console.print(Text(msg.content))
            elif isinstance(msg, ToolMessage):
                text = msg.content if isinstance(msg.content, str) else json.dumps(msg.content, ensure_ascii=False)
                preview = text[:300] + ("…" if len(text) > 300 else "")
                console.print(Text(f"  ← {msg.name}: {preview}", style="dim"))
        history = messages
        console.print()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run()))
