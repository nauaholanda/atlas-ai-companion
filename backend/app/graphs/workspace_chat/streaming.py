from collections.abc import AsyncIterator
from contextlib import aclosing

from langchain_core.messages import AIMessage
from langchain_core.runnables.schema import StreamEvent
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel

from app.graphs.workspace_chat.nodes.assistant import ASSISTANT_TAG
from app.graphs.workspace_chat.nodes.stream_plan_updates import PLAN_UPDATE_EVENT
from app.graphs.workspace_chat.state import ChatState
from app.graphs.workspace_chat.tools.search import SEARCH_TOOL_NAME
from app.schemas.workspace_chat import AssistantChunk, PlanUpdate, ToolActivity


def _frame(name: str, payload: BaseModel) -> bytes:
    return f"event: {name}\ndata:{payload.model_dump_json()}\n\n".encode("utf-8")


def _public_frame(event: StreamEvent) -> bytes | None:
    kind = event["event"]
    if kind == "on_custom_event" and event["name"] == PLAN_UPDATE_EVENT:
        return _frame(PLAN_UPDATE_EVENT, PlanUpdate.model_validate(event["data"]))
    if kind in {"on_tool_start", "on_tool_end"} and event["name"] == SEARCH_TOOL_NAME:
        return _frame(kind, ToolActivity(tool_name=event["name"], call_id=event["run_id"]))
    if kind == "on_chat_model_stream" and ASSISTANT_TAG in event.get("tags", ()):
        chunk = event["data"]["chunk"]
        if isinstance(chunk, AIMessage) and chunk.text:
            return _frame(kind, AssistantChunk(chunk=str(chunk.text)))
    return None


async def stream_chat(graph: CompiledStateGraph, state: ChatState) -> AsyncIterator[bytes]:
    async with aclosing(graph.astream_events(state, version="v2")) as events:
        async for event in events:
            frame = _public_frame(event)
            if frame is not None:
                yield frame
    yield b"event: done\ndata:{}\n\n"
