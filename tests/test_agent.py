"""Offline wiring test with a scripted chat model (no API key needed)."""
import asyncio
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.graph import build_agent, initial_session_state


class ScriptedChatModel(BaseChatModel):
    responses: list[AIMessage]
    index: int = 0
    seen_systems: list[str] = []

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "ScriptedChatModel":
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        for m in messages:
            if isinstance(m, SystemMessage):
                self.seen_systems.append(str(m.content))
                break
        msg = self.responses[self.index]
        self.index += 1
        return ChatResult(generations=[ChatGeneration(message=msg)])


def _call(name: str, args: dict, call_id: str) -> AIMessage:
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id}])


async def _scenario():
    model = ScriptedChatModel(responses=[
        _call("search_products", {"query": "hex bolt m12 50"}, "s1"),
        AIMessage(content="Found 5 possible matches. Which one did you mean?"),
        _call("get_product_details", {"product_id": "P-0001"}, "d1"),
        AIMessage(content="Selected Hex Bolt M12 x 50mm. How many do you need?"),
        _call("add_to_shortlist", {"product_id": "P-0001", "quantity": 5}, "a1"),
        AIMessage(content="Added 5 x Hex Bolt M12 x 50mm to the shortlist."),
    ])
    agent = build_agent(model=model, checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "t1"}}

    r1 = await agent.ainvoke({"messages": [HumanMessage("I need an m12 hex bolt, 50mm")], **initial_session_state()}, config=config)
    assert r1["candidates"][0] == "P-0001" and len(r1["candidates"]) <= 5
    assert r1["messages"][-1].content.startswith("Found 5 possible matches")

    r2 = await agent.ainvoke({"messages": [HumanMessage("the first one")]}, config=config)
    assert r2["selected_product"]["id"] == "P-0001"
    assert r2["messages"][-1].content == "Selected Hex Bolt M12 x 50mm. How many do you need?"

    r3 = await agent.ainvoke({"messages": [HumanMessage("5")]}, config=config)
    assert r3["shortlist"][0]["id"] == "P-0001" and r3["shortlist"][0]["quantity"] == 5
    # Middleware injected the live shortlist into later model calls.
    assert any("Current shortlist: empty." in s for s in model.seen_systems)
    assert any("Hex Bolt M12 x 50mm (P-0001) x5" in s for s in model.seen_systems)


def test_clarification_then_details_then_add_across_turns():
    asyncio.run(_scenario())
