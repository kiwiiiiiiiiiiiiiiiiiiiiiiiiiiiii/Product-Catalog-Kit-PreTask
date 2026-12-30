"""Middleware wrapping the model call: injects the live shortlist into context."""
from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware, ModelRequest


class ShortlistContextMiddleware(AgentMiddleware):
    """Adds the current shortlist to the system prompt on every model call.

    The model can still call view_shortlist, but this keeps quantities visible
    so it does not forget what was already added across turns.
    """

    @staticmethod
    def _enrich(request: ModelRequest) -> ModelRequest:
        state = request.state or {}
        shortlist = state.get("shortlist") or []
        selected = state.get("selected_product") or {}
        lines = []
        if shortlist:
            items = ", ".join(f'{i.get("name", i["id"])} ({i["id"]}) x{i.get("quantity", 1)}' for i in shortlist)
            lines.append(f"Current shortlist: {items}.")
        else:
            lines.append("Current shortlist: empty.")
        if selected:
            lines.append(f"Currently selected product: {selected.get('name')} ({selected.get('id')}).")
        system_prompt = (request.system_prompt or "") + "\n\nSTATE\n" + "\n".join(lines)
        return request.override(system_prompt=system_prompt)

    def wrap_model_call(self, request: ModelRequest, handler):
        return handler(self._enrich(request))

    async def awrap_model_call(self, request: ModelRequest, handler):
        return await handler(self._enrich(request))
