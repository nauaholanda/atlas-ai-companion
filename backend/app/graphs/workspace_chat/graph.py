from typing import Literal

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import BaseTool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.graphs.workspace_chat.nodes.assistant import build_assistant_node
from app.graphs.workspace_chat.nodes.stream_plan_updates import stream_plan_updates
from app.graphs.workspace_chat.nodes.tools import build_tools_node
from app.graphs.workspace_chat.nodes.update_plan import build_update_plan_node
from app.graphs.workspace_chat.state import ChatState


async def route_assistant(state: ChatState) -> Literal["tools", "__end__"]:
    reply = state["messages"][-1]
    if isinstance(reply, AIMessage) and reply.tool_calls:
        return "tools"
    return END


def build_chat_graph(model: BaseChatModel, search: BaseTool) -> CompiledStateGraph:
    graph = StateGraph(ChatState)
    graph.add_node("update_plan", build_update_plan_node(model))
    graph.add_node("stream_plan_updates", stream_plan_updates)
    graph.add_node("assistant", build_assistant_node(model, search))
    graph.add_node("tools", build_tools_node(search))

    graph.add_edge(START, "update_plan")
    graph.add_edge("update_plan", "stream_plan_updates")
    graph.add_edge("update_plan", "assistant")
    graph.add_edge("stream_plan_updates", END)
    graph.add_conditional_edges("assistant", route_assistant)
    graph.add_edge("tools", "assistant")
    return graph.compile()
