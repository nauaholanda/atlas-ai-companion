import asyncio
import contextlib
import json
import unittest
from collections.abc import AsyncIterator
from typing import Any
from unittest.mock import AsyncMock, patch

from httpx import ASGITransport, AsyncClient
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from pydantic import Field

from app.dependencies import get_workspace_chat_graph, workspace_chat_graph_factory
from app.graphs.workspace_chat.graph import build_chat_graph
from app.graphs.workspace_chat.nodes.assistant import ASSISTANT_TAG
from app.graphs.workspace_chat.plan_updates import PlanEdits, apply_plan_edits
from app.graphs.workspace_chat.streaming import stream_chat
from app.graphs.workspace_chat.tools.search import build_search_tool
from app.main import app
from app.schemas.plan import Plan, PlanField


def empty_plan() -> Plan:
    return Plan.model_validate(
        {field: {"status": "TBD", "value": ""} for field in PlanField}
    )


def edits(**fields: Any) -> PlanEdits:
    return PlanEdits.model_validate({**dict.fromkeys(PlanField), **fields})


def decode_frame(frame: bytes) -> tuple[str, dict]:
    assert frame.endswith(b"\n\n")
    name, payload = frame[:-2].decode("utf-8").splitlines()
    return name.removeprefix("event: "), json.loads(payload.removeprefix("data:"))


class ScriptedModel(BaseChatModel):
    edits: PlanEdits
    replies: list[list[AIMessageChunk]]
    extraction: list = Field(default_factory=list)
    assistant_calls: list = Field(default_factory=list)
    tool_bindings: list[bool] = Field(default_factory=list)
    started: asyncio.Event | None = None
    stopped: asyncio.Event | None = None
    gate: asyncio.Event | None = None
    fail_reply: bool = False

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def with_structured_output(self, schema, **kwargs):
        async def extract(messages):
            self.extraction.extend(messages)
            return self.edits

        return RunnableLambda(extract)

    def bind_tools(self, tools, **kwargs):
        return self.bind(tools_enabled=True)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="fallback"))])

    async def _astream(self, messages, stop=None, run_manager=None, **kwargs):
        self.assistant_calls.append(messages)
        self.tool_bindings.append(kwargs.get("tools_enabled", False))
        if self.started is not None:
            self.started.set()
        if self.gate is not None:
            try:
                await self.gate.wait()
            finally:
                if self.stopped is not None:
                    self.stopped.set()
        if self.fail_reply:
            raise RuntimeError("Scripted provider failure")
        for chunk in self.replies.pop(0):
            yield ChatGenerationChunk(message=chunk)


class PlanTests(unittest.TestCase):
    def test_formatting_and_no_op(self):
        proposed = edits(
            destination={
                "status": "DECIDED", "cities": [{"name": "Sao Paulo", "uf": "sp"}]
            },
            period={
                "status": "DECIDED", "start": "2027-07-01", "end": "2027-07-30",
                "summary": None,
            },
            experiences={
                "status": "EXPLORING", "activities": ["Museum visit", "Beach", "Boat tour"]
            },
            transport={
                "status": "DECIDED", "mode": "Bus", "departure": "2027-07-01",
                "company": "Example Bus", "summary": None,
            },
            budget={"status": "DECIDED", "value": "Under R$3,000"},
        )
        plan, changes = apply_plan_edits(empty_plan(), proposed)
        self.assertEqual(len(changes), 5)
        self.assertEqual(plan.destination.value, "São Paulo - SP")
        self.assertEqual(plan.period.value, "07/01/2027 to 07/30/2027")
        self.assertEqual(plan.experiences.value, "Museum visit, Beach, Boat tour")
        self.assertEqual(plan.experiences.status, "EXPLORING")
        self.assertEqual(plan.transport.value, "Bus - 07/01/2027 - Example Bus")
        self.assertEqual(plan.budget.value, "Under R$3,000")
        self.assertEqual(apply_plan_edits(plan, proposed), (plan, []))

    def test_invalid_decisions_are_skipped_and_flexible_updates_apply(self):
        proposed = edits(
            destination={"status": "DECIDED", "cities": [{"name": "Paris", "uf": "CE"}]},
            period={"status": "EXPLORING", "start": None, "end": None, "summary": "July, 30 days"},
            transport={
                "status": "DECIDED", "mode": "Bus", "departure": "2027-07-01",
                "company": None, "summary": None,
            },
            budget={"status": "EXPLORING", "value": "Around R$3,000"},
        )
        plan, changes = apply_plan_edits(empty_plan(), proposed)
        self.assertEqual([change.field for change in changes], ["period", "budget"])
        self.assertEqual(plan.destination.status, "TBD")
        self.assertEqual(plan.transport.status, "TBD")
        self.assertEqual(plan.budget.status, "EXPLORING")

    def test_exploring_cities_and_clearing_a_choice(self):
        proposed = edits(destination={
            "status": "EXPLORING",
            "cities": [{"name": "Fortaleza", "uf": "CE"}, {"name": "Recife", "uf": "PE"}],
        })
        plan, _ = apply_plan_edits(empty_plan(), proposed)
        self.assertEqual(plan.destination.value, "Fortaleza - CE, Recife - PE")
        cleared, changes = apply_plan_edits(
            plan, edits(destination={"status": "TBD", "cities": []})
        )
        self.assertEqual(cleared, empty_plan())
        self.assertEqual(changes[0].status, "TBD")


class ChatTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.queries = []

        @tool("search")
        async def search(query: str) -> list[dict]:
            """Look up current facts."""
            self.queries.append(query)
            return [{"title": "Museum", "url": "https://example.org/museum", "snippet": "Open."}]

        self.search = search

    def run_turn(
        self, model: ScriptedModel, messages=None
    ) -> AsyncIterator[bytes]:
        graph = build_chat_graph(model, self.search)
        return stream_chat(graph, {
            "messages": messages or [HumanMessage(content="Let's go to Fortaleza.")],
            "plan": empty_plan(),
            "changes": [],
            "search_count": 0,
        })

    async def test_plan_is_emitted_while_assistant_is_waiting(self):
        model = ScriptedModel(
            edits=edits(destination={
                "status": "DECIDED", "cities": [{"name": "Fortaleza", "uf": "CE"}],
            }),
            replies=[[AIMessageChunk(content="Fortaleza "), AIMessageChunk(content="is next.\n")]],
            gate=asyncio.Event(),
            started=asyncio.Event(),
        )
        history = [HumanMessage(content=f"Message {index}") for index in range(5)]
        frames = self.run_turn(model, history)
        try:
            event, payload = decode_frame(await asyncio.wait_for(anext(frames), timeout=5))
            self.assertEqual(event, "on_plan_update")
            self.assertEqual(payload["value"], "Fortaleza - CE")
            await asyncio.wait_for(model.started.wait(), timeout=5)
            self.assertFalse(model.gate.is_set())
            self.assertEqual(model.extraction[1:], history[-4:])
            self.assertIn("Fortaleza - CE", model.assistant_calls[0][0].content)
            model.gate.set()
            remaining = [decode_frame(frame) async for frame in frames]
        finally:
            model.gate.set()
            await frames.aclose()
        self.assertEqual(remaining, [
            ("on_chat_model_stream", {"chunk": "Fortaleza "}),
            ("on_chat_model_stream", {"chunk": "is next.\n"}),
            ("done", {}),
        ])

    async def test_search_budget_and_lifecycle(self):
        def search_chunk(*indices):
            return AIMessageChunk(content="", tool_call_chunks=[
                {"name": "search", "id": f"call-{index}", "index": index,
                 "args": json.dumps({"query": f"query {index}"})}
                for index in indices
            ])

        answer = (
            "It is open.\n\n## Information sources\n"
            "- [Museum](https://example.org/museum)\n\n"
            "Which day would you like to visit?"
        )
        model = ScriptedModel(
            edits=edits(),
            replies=[[search_chunk(0)], [search_chunk(1, 2, 3)], [AIMessageChunk(content=answer)]],
        )
        history = [
            HumanMessage(content="Quero visitar Recife."),
            AIMessage(content="O que você quer fazer em Recife?"),
            HumanMessage(content="Can you check whether the museum is open?"),
        ]
        events = [decode_frame(frame) async for frame in self.run_turn(model, history)]
        self.assertEqual(self.queries, ["query 0", "query 1", "query 2"])
        self.assertEqual(model.tool_bindings, [True, True, False])
        for messages in model.assistant_calls:
            self.assertIn("Use the language of the latest user message", messages[0].content)
            self.assertIn("Write replies in Markdown", messages[0].content)
            self.assertIn("after any sources", messages[0].content)
            self.assertEqual(
                next(message for message in reversed(messages) if isinstance(message, HumanMessage)),
                history[-1],
            )
        starts = [data for kind, data in events if kind == "on_tool_start"]
        ends = [data for kind, data in events if kind == "on_tool_end"]
        self.assertEqual(starts, ends)
        self.assertEqual(len({event["call_id"] for event in starts}), 3)
        self.assertTrue(any(
            isinstance(message, ToolMessage) and "https://example.org/museum" in message.content
            for message in model.assistant_calls[-1]
        ))
        self.assertEqual(events[-2:], [
            ("on_chat_model_stream", {"chunk": answer}), ("done", {})
        ])

    async def test_failed_stream_has_no_done(self):
        model = ScriptedModel(edits=edits(), replies=[], fail_reply=True)
        delivered = []
        with self.assertRaisesRegex(RuntimeError, "Scripted provider failure"):
            async for frame in self.run_turn(model):
                delivered.append(decode_frame(frame))
        self.assertEqual(delivered, [])

    async def test_reply_first_interleaving_filters_private_events(self):
        class EventSource:
            async def astream_events(self, state, *, version):
                assert version == "v2"
                for tags, content in (([], "hidden"), ([ASSISTANT_TAG], "Hello ")):
                    yield {
                        "event": "on_chat_model_stream", "tags": tags,
                        "data": {"chunk": AIMessageChunk(content=content)},
                    }
                yield {
                    "event": "on_custom_event", "name": "on_plan_update",
                    "data": {"field": "destination", "status": "DECIDED", "value": "Recife - PE"},
                }

        state = {
            "messages": [], "plan": empty_plan(), "changes": [], "search_count": 0,
        }
        events = [
            decode_frame(frame) async for frame in stream_chat(EventSource(), state)
        ]
        self.assertEqual(events, [
            ("on_chat_model_stream", {"chunk": "Hello "}),
            ("on_plan_update", {"field": "destination", "status": "DECIDED", "value": "Recife - PE"}),
            ("done", {}),
        ])

    async def test_closing_stream_cancels_pending_reply(self):
        model = ScriptedModel(
            edits=edits(budget={"status": "DECIDED", "value": "Under R$3,000"}),
            replies=[],
            gate=asyncio.Event(),
            started=asyncio.Event(),
            stopped=asyncio.Event(),
        )
        async with contextlib.aclosing(self.run_turn(model)) as frames:
            event, _ = decode_frame(await asyncio.wait_for(anext(frames), timeout=5))
            self.assertEqual(event, "on_plan_update")
            await asyncio.wait_for(model.started.wait(), timeout=5)
        self.assertFalse(model.gate.is_set())
        await asyncio.wait_for(model.stopped.wait(), timeout=5)

    async def test_tavily_wrapper_keeps_sources_and_removes_unsupported_urls(self):
        with patch("app.graphs.workspace_chat.tools.search.TavilySearch") as tavily:
            tavily.return_value.ainvoke = AsyncMock(return_value={
                "results": [
                    {"title": "Museum", "url": "https://example.org/museum", "content": "Open."},
                    {"title": "Unknown", "url": "ftp://example.org", "content": "Other."},
                ]
            })
            results = await build_search_tool().ainvoke({"query": "Museums in Recife"})
            tavily.return_value.ainvoke.assert_awaited_once_with({"query": "Museums in Recife"})
        self.assertEqual(results, [
            {"title": "Museum", "url": "https://example.org/museum", "snippet": "Open."},
            {"title": "Unknown", "url": "", "snippet": "Other."},
        ])

    async def test_http_validation_and_response(self):
        model = ScriptedModel(edits=edits(), replies=[[AIMessageChunk(content="Olá!")]])
        graph = build_chat_graph(model, self.search)
        async def override_graph_factory():
            return lambda: graph

        app.dependency_overrides[workspace_chat_graph_factory] = override_graph_factory
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
                self.assertEqual((await client.get("/health")).json(), {"status": "ok"})
                bad = await client.post("/workspace/chat", json={
                    "messages": [{"role": "ai", "content": "Hello"}],
                    "plan": empty_plan().model_dump(mode="json"),
                })
                self.assertEqual(bad.status_code, 422)
                self.assertEqual(model.extraction, [])
                response = await client.post("/workspace/chat", json={
                    "messages": [{"role": "user", "content": "Olá"}],
                    "plan": empty_plan().model_dump(mode="json"),
                })
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.headers["content-type"].startswith("text/event-stream"))
                self.assertEqual(response.content, (
                    'event: on_chat_model_stream\ndata:{"chunk":"Olá!"}\n\n'
                    'event: done\ndata:{}\n\n'
                ).encode())
        finally:
            app.dependency_overrides.clear()
        self.assertEqual(get_workspace_chat_graph.cache_info().misses, 0)
