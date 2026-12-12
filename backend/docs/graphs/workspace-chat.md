# Workspace chat graph

The workspace chat graph processes one travel-planning turn. It applies decisions from the latest user message, publishes the changed fields, and generates a reply using the updated plan. Plan events can reach the workspace while the assistant is still working.

`graph.py` registers the nodes and wires their edges. The node implementations live under `nodes/`, with one module per node. [Graph wiring](../../app/graphs/workspace_chat/graph.py) · [Architecture decision](../../../docs/decisions/workspace-chat-parallel-streaming.md)

## Topology

```mermaid
flowchart TD
    Start([START]) --> Update["update_plan"]
    Update --> Publish["stream_plan_updates"]
    Update --> Assistant["assistant"]
    Publish --> End([END])
    Assistant -->|Tool calls requested| Tools["tools"]
    Tools -->|Tool messages| Assistant
    Assistant -->|Reply complete| End
```

**Update plan** writes the new plan before the graph starts the two parallel branches. Both branches receive the updated plan. The event branch publishes each change once, while the assistant branch may visit the tool node several times. The run completes when both branches finish.

## State

The endpoint initializes this state for every request. The compiled graph and model are reused in the backend process. [State definition](../../app/graphs/workspace_chat/state.py)

| Key | Type and initial value | Updates |
| --- | --- | --- |
| `messages` | `list[BaseMessage]` built from the chronological request history. The router maps `user` to `HumanMessage` and `ai` to `AIMessage`. | The assistant appends its messages. The tool node appends one `ToolMessage` per requested call. |
| `plan` | `Plan` from the client's snapshot. Each field contains a status and display value. | The update node replaces changed fields before the parallel branches start. |
| `changes` | `list[PlanUpdate]`, initially empty. | The update node records one complete replacement per changed field. The event node reads the list. |
| `search_count` | `int`, initially zero. | The tool node increments the counter for each Tavily invocation. It resets with the next HTTP request. |

## Nodes and functions

### `update_plan`

Calls `extract_plan_edits()` with the current plan and up to the last four conversation messages. The extractor uses `gpt-4o-mini` with strict structured output to propose a field edit or `null` for each field. The latest user message supplies the decision or tentative choice. Earlier messages give context for references such as “the second one.”

`apply_plan_edits()` formats and validates the proposed values before comparing them with the incoming plan. It uses an offline IBGE city and state lookup for destination edits, validates calendar dates and date order, formats decided outbound transport, and joins the activity list. It skips invalid or unchanged fields individually. A change in either status or value produces an update. The node returns the resulting plan and the list of updates.

[Plan extraction and normalization](../../app/graphs/workspace_chat/plan_updates.py) · [Bundled city lookup](../../app/graphs/workspace_chat/data/brazilian_cities.json)

### `stream_plan_updates`

Dispatches one custom LangChain event named `on_plan_update` per change. The payload is a dictionary with `field`, `status`, and `value`. The node leaves state untouched and finishes immediately on turns with no updates.

### `assistant` (`run_assistant()`)

Sends the updated plan and accumulated conversation to `gpt-4o-mini`. The assistant is instructed to stay within the Brazil travel scope, clarify ambiguous plan changes, and search when the user requests a lookup or current information is needed. It uses the language of the latest user message unless the user explicitly requests another language. That rule also applies after tool calls. The prompt requests Markdown and a focused closing question about the current topic or the next open plan field. When the reply uses sources with usable URLs, the **Information sources** list appears before the question.

The assistant has Tavily available while the search count is below three. The model is configured for sequential tool calls. Once the count reaches three, the assistant uses the base model with no tools available and finishes with the context already collected. `route_assistant()` goes to `tools` when the latest assistant message contains tool calls and ends the branch when it has a reply.

### `tools` (`run_tools()`)

Processes requested calls, enforces the three-invocation cap in code, and returns to the assistant with tool messages. Each executed Tavily call returns up to five results reduced to title, snippet, and usable HTTP or HTTPS URL. Requests beyond the cap receive a tool message describing the exhausted search budget. Those requests consume zero Tavily invocations.

The internal `ToolMessage.tool_call_id` connects the result to the model's tool call. The public SSE `call_id` comes from the tool event's LangChain `run_id`, which pairs the start and end of the executed invocation.

[Tavily wrapper](../../app/graphs/workspace_chat/tools/search.py)

## Streaming boundary

The SSE adapter consumes `graph.astream_events(state, version="v2")`. It forwards plan custom events, lifecycle events for the public `search` tool, and visible text from assistant-tagged model events. It skips internal graph events, extractor output, tool arguments, and raw tool results. Assistant chunks preserve whitespace. The plan and assistant events may arrive in either order.

After normal exhaustion of the graph iterator, the adapter sends one final `done`. When the stream closes early, the adapter closes the iterator. Runtime errors can end the stream before `done`.

[SSE adapter](../../app/graphs/workspace_chat/streaming.py) · [Shared SSE contract](../../../docs/contracts/events_streaming.md)
