# Workspace plan status rules

Each plan field has one status and one display value. Atlas uses the latest user message to decide whether a field needs to change. Earlier messages can clarify a reference, and the current plan helps Atlas preserve decisions the user has already made.

| Status | Meaning |
| --- | --- |
| `TBD` | The field is unset or the user cleared it. The value is an empty string. |
| `EXPLORING` | The user is considering an option or has shared part of a decision. The value shows what is currently being considered. |
| `DECIDED` | The user has settled on a choice and supplied enough detail for that field. The value shows the confirmed choice. |

## Rules by field

| Field | `EXPLORING` | `DECIDED` |
| --- | --- | --- |
| **Destination** | The user is weighing Brazilian destinations. The value can list multiple options, such as `Fortaleza - CE, Recife - PE`. | The user chooses one unambiguous Brazilian city. Show it as `City - UF`, for example `Fortaleza - CE`. |
| **Period** | The dates are flexible or incomplete. Use a short description such as `July 2027, 30 days`. | Both start and end dates are firm. Show `mm/dd/yyyy to mm/dd/yyyy`, for example `07/01/2027 to 07/30/2027`. |
| **Experiences** | At least one listed activity is tentative. Show all activities together in one comma-separated list. | The user clearly intends to do every listed activity. Use the same list format, for example `Museum visit, beach walk, boat tour`. |
| **Transport** | The outbound mode, departure date, or company is tentative or incomplete. Show the details the user is considering. | The outbound mode, departure date, and company are all firm. Show `Mode - mm/dd/yyyy - Company name`, for example `Bus - 07/01/2027 - Example Bus Company`. |
| **Budget** | The user is considering an amount, range, or limit, such as `Around R$3,000`. | The user commits to an amount, range, or spending limit, such as `Under R$3,000`. Preserve the currency and stated qualifier. |

## How fields change

- A clear choice can move a field directly from `TBD` to `DECIDED`. An explicit request to reopen a decision moves it to `EXPLORING` when the user is considering options. A request to clear it returns it to `TBD`.
- A question, an assistant suggestion, or a search result alone leaves the plan as it is. When the user's intent is ambiguous, Atlas can ask for clarification and preserve the affected field.
- Adding an experience preserves the activities already selected. Confirmed and tentative activities share one display list and one status.
- Return travel does not change the outbound transport field.
- Repeating the same status and value produces no plan update. A turn can change several fields, with one update per changed field.
