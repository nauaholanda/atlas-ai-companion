from langchain_core.language_models import BaseChatModel

from app.graphs.workspace_chat.plan_updates import PlanEdits, apply_plan_edits, extract_plan_edits
from app.graphs.workspace_chat.state import ChatState


def build_update_plan_node(model: BaseChatModel):
    extractor = model.with_structured_output(PlanEdits, method="json_schema", strict=True)

    async def update_plan(state: ChatState) -> dict:
        proposed = await extract_plan_edits(extractor, state["plan"], state["messages"])
        plan, changes = apply_plan_edits(state["plan"], proposed)
        return {"plan": plan, "changes": changes}

    return update_plan
