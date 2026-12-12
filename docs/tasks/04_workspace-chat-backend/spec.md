# Workspace chat backend specification

Status is approved.

## Overview

Add `POST /workspace/chat` to handle one travel-planning turn. A message can change the trip plan, ask for advice, or do both. The backend detects changes from the latest user message, then emits those changes while the assistant generates its reply. The workspace can update the plan as soon as the events arrive.

## Scope

This task covers the FastAPI endpoint, the LangGraph chat graph, the Tavily integration, and the shared request and streaming contracts. Workspace UI implementation and durable conversation storage are outside the proposed v1 scope. The frontend supplies the conversation and plan snapshot on each request.

Atlas v1 helps plan trips to destinations in Brazil. Destination recommendations and plan updates must stay within Brazil.

The first deployment is internal. Automated retries and application-level recovery from runtime errors are outside the v1 scope.

## Endpoint

The endpoint accepts a JSON object with two properties.

| Property   | Draft request shape                                                                                                                                          |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `messages` | Non-empty array of `{role, content}` objects, oldest first. Roles are `user` and `ai`. Content is nonblank text. The final message must have role `user`.    |
| `plan`     | An object with five required keys. The keys are `destination`, `experiences`, `period`, `transport`, and `budget`. Each field has a `status` and a string `value`. |

Proposed validation returns HTTP `422` for an invalid request before opening the stream. An accepted request starts an SSE response. For v1, the plan snapshot belongs to the client, which applies streamed updates and sends its latest state on the next turn.

Use `destination` in both the request and plan events, matching the [streaming contract example](../../contracts/events_streaming.md). Document the allowed field names when finalizing the shared contracts.

## Chat graph

```mermaid
flowchart TD
    A([START]) --> B[Update plan]
    B --> C[Stream plan updates]
    B --> D[Assistant]
    C --> F([END])
    D -. Calls Tavily .-> E[Tools]
    E -->|Returns tool result| D
    D -. Finishes reply .-> F
```

1. **Update plan.** Send the current plan and up to the last four messages, including the final user message, to `gpt-4o-mini`. Extract structured changes from the final user message. Earlier messages can resolve references such as “the second option.” Validate the changes, apply them to the plan in graph state, and record only fields whose status or value changed.
2. **Stream plan updates.** Emit one custom event per changed field. Each event carries the complete new field value and status. The node emits zero events when there are zero changes.
3. **Assistant.** Run in parallel with the plan event node. Use `gpt-4o-mini`, the updated plan, and conversation history. Stream visible reply text and route to the tool node when the model calls Tavily.
4. **Tools.** Run Tavily and return the results to the assistant so it can continue responding. Tool activity is visible to the client through start and end events.

Both parallel nodes receive the plan produced by **Update plan**. The client can apply a plan event while the assistant is working. Plan, tool, and reply events may interleave, and the frontend applies each event as it arrives. The plan event node only publishes changes already applied in graph state.

## Plan behavior

The latest user message can choose, revise, reopen, or clear a field. Suggestions from the assistant and search results can inform the reply. A field changes when the latest user message expresses that intent. A request for ideas can leave an existing decision in place.

### Field values

The following formats apply to the display string carried by the request and plan update events.

| Field | Status and display rules |
| --- | --- |
| `destination` | An explicitly chosen Brazilian city is `DECIDED` and displays as `City - UF`, using the state's two-letter abbreviation, for example `Fortaleza - CE`. While the user is choosing, use `EXPLORING` and allow multiple Brazilian destinations in the value. |
| `period` | Use `DECIDED` only when the user has settled on both start and end dates. Display them as `mm/dd/yyyy to mm/dd/yyyy`, for example `07/01/2027 to 07/30/2027`. Keep flexible or incomplete dates `EXPLORING` with a concise description such as `July 2027, 30 days`. |
| `experiences` | Use `DECIDED` when the user expresses a clear intention to do all listed activities. Use `EXPLORING` when any listed activity is tentative. Display all activities in one comma-separated list, for example `Museum visit, beach walk, boat tour`. Status applies to the whole list. Adding an activity preserves existing selections. |
| `transport` | Track only the outbound leg. Use `DECIDED` only when the user has settled on its mode, travel date, and company. Display `Mode - mm/dd/yyyy - Company name`, for example `Bus - 07/01/2027 - Example Bus Company`. Keep tentative or incomplete selections `EXPLORING`. |
| `budget` | Use `DECIDED` when the user commits to a budget or spending limit. Use `EXPLORING` when the user is considering one or expresses doubt. Preserve the amount, currency, and any stated qualifier in the display string. |

A cleared field uses `TBD` with an empty string under the current draft default.

### Examples

| Latest user message | Expected change |
| --- | --- |
| “Let’s go with Fortaleza.” | Set `destination` to `DECIDED` with value `Fortaleza - CE` when the city is unambiguous. |
| “I’m picking between Fortaleza and Recife.” | Set `destination` to `EXPLORING` with both cities in the value. |
| “Sometime in July 2027 for around 30 days.” | Set `period` to `EXPLORING` with a short description of the flexible timing. |
| “Let’s fly on July 1, 2027. I still need to pick an airline.” | Set `transport` to `EXPLORING` because the company is open. |
| “Let’s take the bus back on July 30, 2027.” | Leave the outbound `transport` field unchanged. |
| “Clear the destination. I’ll choose it later.” | Set `destination` to `TBD` with an empty value. |
| “Add a boat tour too.” | Replace the `experiences` value with the full selection, preserving already selected activities. |
| “I want to do the boat tour.” | Record the boat tour as a confirmed choice. When the whole selection is firm, set `experiences` to `DECIDED`. |
| “I was thinking about a boat tour.” | Record the activity under consideration and set `experiences` to `EXPLORING`. |
| “Keep the trip under R$3,000.” | Set `budget` to `DECIDED` with value `Under R$3,000`. |
| “I’m thinking around R$3,000, but I’m not sure.” | Set `budget` to `EXPLORING` with value `Around R$3,000`. |

If a reference is ambiguous, preserve the affected field and let the assistant ask for clarification. If the user repeats the value and status already in the plan, emit zero updates for that field.

## Search and sources

Use Tavily when the user asks for a lookup or when current information is needed to answer or make recommendations. Allow up to three Tavily invocations across the entire turn. This allows the assistant to look up the answer first and then research recommendations. Once the limit is reached, the assistant completes the reply using the information already available.

When usable source links are available for information used in the reply, append an **Information sources** section at the end of the assistant response. List each source as a bullet with its title linked to its URL.

## Streaming

The endpoint consumes `graph.astream_events(..., version="v2")` and serializes supported events using the [Atlas SSE contract](../../contracts/events_streaming.md).

| Public event                      | Source                                                                                                          |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| `on_plan_update`                  | A custom event from **Stream plan updates** carrying `field`, `status`, and `value`.                            |
| `on_tool_start` and `on_tool_end` | Tavily invocation lifecycle. Both events carry the same `tool_name` and `call_id` for an individual invocation. |
| `on_chat_model_stream`            | Visible assistant text, with whitespace preserved and chunk order maintained.                                   |
| `done` | Successful completion of the entire turn, after both branches and all other public events finish. |
| `error` | Terminal failure event defined in the shared contract for use when explicit error handling is added. |

Extraction output, tool arguments, tool results, and internal LangGraph events stay on the backend. A v1 stream may end before `done` if processing is interrupted. On client disconnect, stop processing the turn where possible.

## Acceptance criteria

- [ ] A valid request returns UTF-8 SSE frames conforming to the Atlas contract. An invalid request receives a validation response before streaming begins.
- [ ] The decision model receives the current plan and at most four recent messages. The latest user message is the source of plan edits.
- [ ] A turn that changes multiple fields emits one event per changed field. Ambiguous and repeated values produce no corresponding field update.
- [ ] Destination recommendations and updates cover Brazilian destinations. A decided destination displays as `City - UF`, and an exploring destination can contain multiple options.
- [ ] A period becomes `DECIDED` only with firm start and end dates, and transport becomes `DECIDED` only with a firm outbound mode, date, and company. Both use the specified date format in their decided values. Return travel does not change the outbound transport field.
- [ ] Experiences display as one comma-separated list with a single status. A mix of firm and tentative activities displays both and uses `EXPLORING`. An appended activity preserves existing selections.
- [ ] Confident selections of experiences or budget can produce `DECIDED`. Tentative choices stay `EXPLORING`.
- [ ] The assistant receives the updated plan. A plan event can reach the client while a deliberately delayed assistant reply is still pending.
- [ ] A turn without plan changes can still stream a reply. Clients can consume valid streams with plan events before or after the first reply chunk.
- [ ] A successful Tavily call produces paired start and end events with the same invocation ID and gives the result to the assistant.
- [ ] A turn executes at most three Tavily calls, even if the assistant requests more. A reply based on search results ends with titled source links when usable URLs are available.
- [ ] A successful stream emits `done` exactly once and only after all plan, tool, and reply events have been sent.
- [ ] The SSE payloads expose only supported fields. The reply text preserves chunk order and whitespace.
