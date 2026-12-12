from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.runnables import RunnableConfig

from app.graphs.workspace_chat.state import ChatState

PLAN_UPDATE_EVENT = "on_plan_update"


async def stream_plan_updates(state: ChatState, config: RunnableConfig) -> dict:
    for change in state["changes"]:
        await adispatch_custom_event(
            PLAN_UPDATE_EVENT, change.model_dump(mode="json"), config=config
        )
    return {}
