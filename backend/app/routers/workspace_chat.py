from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph.state import CompiledStateGraph

from app.dependencies import workspace_chat_graph_factory
from app.graphs.workspace_chat.graph import ChatState
from app.graphs.workspace_chat.streaming import stream_chat
from app.schemas.workspace_chat import WorkspaceChatRequest

router = APIRouter()


@router.post(
    "/workspace/chat",
    response_class=StreamingResponse,
    responses={200: {"content": {"text/event-stream": {"schema": {"type": "string"}}}}},
)
async def workspace_chat(
    body: WorkspaceChatRequest,
    get_graph: Annotated[Callable[[], CompiledStateGraph], Depends(workspace_chat_graph_factory)],
) -> StreamingResponse:
    state: ChatState = {
        "messages": [
            HumanMessage(content=message.content)
            if message.role == "user"
            else AIMessage(content=message.content)
            for message in body.messages
        ],
        "plan": body.plan,
        "changes": [],
        "search_count": 0,
    }
    return StreamingResponse(
        stream_chat(get_graph(), state),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )
