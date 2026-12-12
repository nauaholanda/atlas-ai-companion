from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class PlanField(StrEnum):
    DESTINATION = "destination"
    EXPERIENCES = "experiences"
    PERIOD = "period"
    TRANSPORT = "transport"
    BUDGET = "budget"


class PlanStatus(StrEnum):
    DECIDED = "DECIDED"
    EXPLORING = "EXPLORING"
    TBD = "TBD"


class PlanValue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: PlanStatus
    value: str


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    destination: PlanValue
    experiences: PlanValue
    period: PlanValue
    transport: PlanValue
    budget: PlanValue
