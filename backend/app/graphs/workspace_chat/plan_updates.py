import json
from datetime import date
from functools import cache
from pathlib import Path
from unicodedata import normalize

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_core.runnables import Runnable
from pydantic import BaseModel

from app.schemas.plan import Plan, PlanField, PlanStatus, PlanValue
from app.schemas.workspace_chat import PlanUpdate

EXTRACTION_INSTRUCTIONS = """
Extract travel plan changes explicitly supported by the final user message.
The current plan and earlier messages are context for interpreting that message.
A question or an assistant suggestion alone never changes the plan. Return null for each
unchanged or ambiguous field. Use TBD with empty or null details to clear a field.
Only record changes about destinations in Brazil. If several cities could match a name
and the user has not identified one, leave the field unchanged. Use DECIDED for a chosen city
and EXPLORING for possible cities. Supply each city name with its two-letter Brazilian UF.
Use DECIDED for a period only if the start and end dates are firm. Use ISO dates YYYY-MM-DD
and a short display summary for a flexible or incomplete period.
Work with the full list of experiences, preserving existing choices on appends and removing
only what the user drops. Use DECIDED when all are firm and EXPLORING if any are tentative.
Transport covers only the outbound leg. Use DECIDED only if mode, date and company are firm.
Supply the date as YYYY-MM-DD, and a short display summary for incomplete or tentative transport.
For budget, use DECIDED for a commitment and EXPLORING for a tentative choice. Preserve
the currency, amount, and any qualifier the user states. Keep display text concise and use
the user's language for prose. Never invent missing details.
""".strip()


class City(BaseModel):
    name: str
    uf: str


class DestinationEdit(BaseModel):
    status: PlanStatus
    cities: list[City]


class PeriodEdit(BaseModel):
    status: PlanStatus
    start: str | None
    end: str | None
    summary: str | None


class ExperiencesEdit(BaseModel):
    status: PlanStatus
    activities: list[str]


class TransportEdit(BaseModel):
    status: PlanStatus
    mode: str | None
    departure: str | None
    company: str | None
    summary: str | None


class PlanEdits(BaseModel):
    destination: DestinationEdit | None
    experiences: ExperiencesEdit | None
    period: PeriodEdit | None
    transport: TransportEdit | None
    budget: PlanValue | None


def _fold_city(name: str) -> str:
    return "".join(
        char for char in normalize("NFKD", name.casefold()) if char.isalnum()
    )


@cache
def _brazilian_cities() -> dict[tuple[str, str], str]:
    data_path = Path(__file__).with_name("data") / "brazilian_cities.json"
    cities_by_uf = json.loads(data_path.read_text(encoding="utf-8"))
    return {
        (uf, _fold_city(city)): city
        for uf, cities in cities_by_uf.items()
        for city in cities
    }


def _destination_value(edit: DestinationEdit) -> str | None:
    values = []
    for city in edit.cities:
        uf = city.uf.strip().upper()
        city_name = _brazilian_cities().get((uf, _fold_city(city.name)))
        if city_name is None:
            return None
        values.append(f"{city_name} - {uf}")
    unique = list(dict.fromkeys(values))
    if edit.status is PlanStatus.DECIDED and len(unique) != 1:
        return None
    return ", ".join(unique)


def _date(value: str | None) -> date | None:
    if value is None:
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def _display_date(value: date) -> str:
    return f"{value.month:02d}/{value.day:02d}/{value.year:04d}"


def _period_value(edit: PeriodEdit) -> str | None:
    if edit.status is PlanStatus.EXPLORING:
        return edit.summary
    start, end = _date(edit.start), _date(edit.end)
    if start is None or end is None or end < start:
        return None
    return f"{_display_date(start)} to {_display_date(end)}"


def _transport_value(edit: TransportEdit) -> str | None:
    if edit.status is PlanStatus.EXPLORING:
        return edit.summary
    departure = _date(edit.departure)
    if departure is None or not edit.mode or not edit.company:
        return None
    mode, company = edit.mode.strip(), edit.company.strip()
    if not mode or not company:
        return None
    return f"{mode} - {_display_date(departure)} - {company}"


def _edit_value(
    edit: DestinationEdit | PeriodEdit | ExperiencesEdit | TransportEdit | PlanValue,
) -> str | None:
    if edit.status is PlanStatus.TBD:
        return ""
    if isinstance(edit, DestinationEdit):
        return _destination_value(edit)
    if isinstance(edit, PeriodEdit):
        return _period_value(edit)
    if isinstance(edit, ExperiencesEdit):
        activities = dict.fromkeys(activity.strip() for activity in edit.activities)
        return ", ".join(activity for activity in activities if activity)
    if isinstance(edit, TransportEdit):
        return _transport_value(edit)
    return edit.value


def apply_plan_edits(plan: Plan, edits: PlanEdits) -> tuple[Plan, list[PlanUpdate]]:
    updates = {}
    changes = []
    for field in PlanField:
        edit = getattr(edits, field.value)
        if edit is None:
            continue
        value = _edit_value(edit)
        if value is None or (edit.status is PlanStatus.DECIDED and not value.strip()):
            continue
        field_value = PlanValue(status=edit.status, value=value.strip())
        if field_value == getattr(plan, field.value):
            continue
        updates[field.value] = field_value
        changes.append(PlanUpdate(field=field, **field_value.model_dump()))
    return plan.model_copy(update=updates), changes


async def extract_plan_edits(
    extractor: Runnable, plan: Plan, messages: list[BaseMessage]
) -> PlanEdits:
    prompt = SystemMessage(
        content=f"{EXTRACTION_INSTRUCTIONS}\n\nCurrent plan:\n{plan.model_dump_json()}"
    )
    return await extractor.ainvoke([prompt, *messages[-4:]])
