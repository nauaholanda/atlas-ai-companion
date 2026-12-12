import json

from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import BaseTool

from app.graphs.workspace_chat.state import ChatState

MAX_SEARCHES = 3


def build_tools_node(search: BaseTool):
    async def run_tools(state: ChatState) -> dict:
        search_count = state["search_count"]
        reply = state["messages"][-1]
        assert isinstance(reply, AIMessage)
        tool_messages = []
        for call in reply.tool_calls:
            call_id = call.get("id")
            if not call_id:
                raise ValueError("Search tool call is missing an ID")
            if call["name"] != search.name:
                content = "This tool is unavailable."
            elif search_count < MAX_SEARCHES:
                search_count += 1
                results = await search.ainvoke(call["args"])
                content = json.dumps(results, ensure_ascii=False)
            else:
                content = "The three-search budget for this turn is exhausted."
            tool_messages.append(ToolMessage(content=content, tool_call_id=call_id))
        return {
            "messages": [*state["messages"], *tool_messages],
            "search_count": search_count,
        }

    return run_tools
