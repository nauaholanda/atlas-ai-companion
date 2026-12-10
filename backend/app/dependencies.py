from collections.abc import Callable
from functools import cache

from langchain_openai import ChatOpenAI
from langgraph.graph.state import CompiledStateGraph

from app.graphs.workspace_chat.graph import build_chat_graph
from app.graphs.workspace_chat.tools.search import build_search_tool


@cache
def get_workspace_chat_graph() -> CompiledStateGraph:
    model = ChatOpenAI(model="gpt-4o-mini", max_retries=0)
    return build_chat_graph(model, build_search_tool())


async def workspace_chat_graph_factory() -> Callable[[], CompiledStateGraph]:
    # FastAPI can resolve dependencies before request-body validation finishes.
    return get_workspace_chat_graph
