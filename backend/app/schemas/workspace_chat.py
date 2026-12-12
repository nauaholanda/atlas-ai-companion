from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.plan import Plan, PlanField, PlanValue


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["user", "ai"]
    content: str

    @field_validator("content")
    @classmethod
    def require_nonblank_content(cls, content: str) -> str:
        if not content.strip():
            raise ValueError("Message content must not be blank")
        return content


class WorkspaceChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    messages: list[ChatMessage] = Field(min_length=1)
    plan: Plan

    @model_validator(mode="after")
    def require_user_turn(self) -> Self:
        if self.messages[-1].role != "user":
            raise ValueError("The final message must have role user")
        return self


class PlanUpdate(PlanValue):
    field: PlanField


class ToolActivity(BaseModel):
    tool_name: str
    call_id: str


class AssistantChunk(BaseModel):
    chunk: str
