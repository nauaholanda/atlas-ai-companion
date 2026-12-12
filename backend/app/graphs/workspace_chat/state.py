from typing import TypedDict

from langchain_core.messages import BaseMessage

from app.schemas.plan import Plan
from app.schemas.workspace_chat import PlanUpdate


class ChatState(TypedDict):
    messages: list[BaseMessage]
    plan: Plan
    changes: list[PlanUpdate]
    search_count: int
