# Implementation plan for the workspace chat backend

Status is approved.

[Approved specification](./spec.md) · [SSE contract](../../contracts/events_streaming.md)

## Approach

Add a FastAPI route backed by a compiled LangGraph `StateGraph`. Each request has its own messages, plan, plan changes, and search count. The graph applies the plan changes before starting the parallel event and assistant branches. The endpoint streams public events as they arrive and emits `done` after the entire graph completes successfully.

Use `langgraph`, `langchain-openai`, and `langchain-tavily` with the existing uv project. The frontend consumes the shared contracts. No frontend UI or deployment changes are part of this plan.

## Backend layout

```text
backend/
├── app/
│   ├── main.py
│   ├── dependencies.py
│   ├── routers/
│   │   └── workspace_chat.py
│   ├── schemas/
│   │   ├── plan.py
│   │   └── workspace_chat.py
│   └── graphs/
│       └── workspace_chat/
│           ├── graph.py
│           ├── state.py
│           ├── plan_updates.py
│           ├── streaming.py
│           ├── nodes/
│           │   ├── update_plan.py
│           │   ├── stream_plan_updates.py
│           │   ├── assistant.py
│           │   └── tools.py
│           ├── data/
│           │   └── brazilian_cities.json
│           └── tools/
│               └── search.py
├── tests/
│   └── workspace_chat/
└── docs/
    └── workspace_chat.md
```

- `main.py` registers the workspace chat router alongside the health route. `routers/workspace_chat.py` validates the request, gets the graph through FastAPI dependency injection, and starts the SSE response.
- `schemas/plan.py` owns reusable plan fields and statuses. `schemas/workspace_chat.py` owns the chat request and public event payload models.
- `graphs/workspace_chat/graph.py` registers nodes and wires their edges. `state.py` defines the shared turn state, and `nodes/` contains the four node implementations. The tools node enforces the per-turn search limit. `plan_updates.py` extracts, validates, and formats plan changes using the city lookup in `data/`. `tools/search.py` configures Tavily and prepares results for the assistant. `streaming.py` maps graph events to SSE and emits `done` after successful graph completion.
- `backend/docs/workspace_chat.md` documents the endpoint and graph. The backend guide links to the shared HTTP contract in `docs/contracts/workspace_chat.md` and the existing SSE contract.

### Model initialization

Define `get_workspace_chat_graph()` in `app/dependencies.py`. On first use, it reads provider configuration from server-side environment variables, initializes `ChatOpenAI(model="gpt-4o-mini")` and Tavily, and passes them to the graph factory. Reuse the compiled graph across requests in the same backend process. Messages, the plan, and the search count belong to each graph invocation.

The graph factory receives one base chat model. It derives a structured-output configuration for plan extraction and a Tavily-enabled configuration for assistant replies. After the third search, the graph uses the base model with no tools available. The health route can run without provider credentials. Tests can call the graph factory with fake providers or override the FastAPI dependency.

### Initialization wizard

The wizard can send a starting plan through the first chat request. A backend wizard route can reuse `schemas/plan.py` if server-side initialization becomes necessary. A wizard graph can reuse the provider initialization when it needs a model. Wizard-specific modules and additional context fields can be introduced with the wizard.

## Technical decisions for review

| Decision | Proposed approach | Trade-off |
| --- | --- | --- |
| Plan extraction | Use `ChatOpenAI.with_structured_output(..., method="json_schema")` to extract proposed edits. Let Python validate and render dates, destinations, and activity lists before changing state. Keep display strings on the wire. | Model-formatted strings take less code but make invalid dates, incomplete decided values, and formatting drift harder to catch. |
| Brazilian destinations | Use a small checked-in city and UF lookup derived from official IBGE locality data to validate and canonicalize proposed city updates. Keep ambiguous choices open and let the assistant ask for clarification. | Prompt guidance alone avoids maintaining a dataset. A local lookup catches unsupported or mismatched city and UF pairs without a network call during the turn. |
| Search loop | Bind Tavily with parallel tool calls disabled. Track the number of actual invocations in graph state and use a model call without tools once the count reaches three. | A dedicated search-planning step could simplify tool routing but would add a model call and would give up the assistant-led follow-up search loop. |
| Source footer | Pass each result's title and URL back with its snippet. Instruct the assistant to append links from the results it used in an **Information sources** section. | A server-generated list would guarantee valid links but would need explicit source selection from the model to avoid listing unused results. |
| SSE adapter | Use FastAPI `StreamingResponse` with an async iterator over `astream_events(version="v2")`. Map the supported events to the exact Atlas wire format. | A third-party SSE response class could provide built-in transport features. The current contract needs only named events with a single JSON data line and explicit completion. |

[ChatOpenAI structured output](https://docs.langchain.com/oss/python/integrations/chat/openai#structured-output) · [IBGE localities](https://www.ibge.gov.br/estatisticas/sociais/educacao/27385-localidades.html) · [Tavily integration](https://docs.langchain.com/oss/python/integrations/tools/tavily_search) · [FastAPI streaming responses](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse)

## Implementation steps

### S1 — Define the request contract and backend schemas

- **Status** COMPLETED
- **Area** Shared contracts and backend
- **Dependencies** None
- **Parallel work** None
- Document the request and response for `POST /workspace/chat` in `docs/contracts/workspace_chat.md`. Define the two message roles, the five plan keys, the status enum, validation responses, and the reference to the SSE contract. Specify the allowed `field` values for SSE plan updates.
- Add matching Pydantic models in `schemas/`. Translate HTTP messages to LangChain message objects at the endpoint boundary. Accept valid conversation history and reject empty or blank messages, unsupported roles, a final assistant message, and invalid plan shapes before starting the graph.
- **Validation** Compare schema examples to the approved spec and check valid and invalid request bodies against the models.
- **Result** Valid request and four invalid message cases verified against the schemas.

### S2 — Apply plan edits and publish plan events

- **Status** COMPLETED
- **Area** Backend
- **Dependencies** S1
- **Parallel work** S3 after the graph state keys and node interfaces are defined
- Give the extractor the plan snapshot and at most four recent messages. Apply only changes supported by the final user message. Normalize decided dates and outbound transport, render experience lists as comma-separated text, and validate Brazilian city and UF pairs with the local lookup.
- Compare the normalized fields with the request snapshot. Store the updated plan and changed fields before the graph fans out. The plan event node dispatches a custom event for each changed field and leaves the plan state untouched.
- **Validation** Use scripted model output to cover zero and multiple updates, repeated values, ambiguous and foreign destinations, flexible periods, mixed activities, firm and tentative budgets, incomplete transport, and return travel.
- **Result** Verified normalized destination, dates, outbound transport, and experience values, along with flexible fields, invalid edits, and no-op updates.

### S3 — Implement the assistant and bounded Tavily loop

- **Status** COMPLETED
- **Area** Backend
- **Dependencies** S1
- **Parallel work** S2
- Define the assistant and search tool around the providers injected into the graph factory. Pass the updated plan and conversation into the assistant prompt, with instructions for Brazilian destinations, when to search, and how to include sources.
- Route tool calls to the Tavily node, pass tool results back as tool messages, and count invocations before launching them. Enforce the cap in backend code even if the model asks for additional calls. Hand the accumulated results to a tool-free assistant call when the budget is exhausted.
- **Validation** Simulate a direct reply, lookup plus follow-up recommendation, and requests for more than three searches. Verify the assistant sees the updated plan, receives the tool results, and includes titled source links at the end when sources are used.
- **Result** Verified real graph routing with scripted model and tool responses, matched tool events, and enforced the three-search cap.

### S4 — Wire the graph to the streaming endpoint

- **Status** COMPLETED
- **Area** Backend
- **Dependencies** S2, S3
- **Parallel work** None
- Compile the state graph with two outgoing edges from **Update plan**. Wire the lazy provider lifecycle through `get_workspace_chat_graph()` and open the stream on the validated POST route. Convert plan custom events, Tavily lifecycle events, and visible assistant text to public SSE frames. Preserve chunk whitespace and use the same invocation ID for each tool start and end pair.
- Emit `done` after normal exhaustion of the graph event iterator. Close the iterator on cancellation and allow runtime failures to terminate the stream under the v1 contract.
- **Validation** Verify real graph event mappings with fake providers, then exercise the HTTP route. Gate the assistant in a test and assert that the plan event arrives before the assistant is released. Test a valid interleaving with reply text first, clean completion, and error or disconnect before completion.
- **Result** Verified the HTTP route, UTF-8 framing, parallel event delivery, both event orders, and interruption before completion.

### S5 — Verify and document the integrated backend

- **Status** COMPLETED
- **Area** Backend and documentation
- **Dependencies** S4
- **Parallel work** None
- Sync the backend environment with uv, run the backend test suite with fake providers, and check the existing health endpoint. Run a live-provider smoke check if credentials are available. Keep credentials and provider payloads out of validation output.
- Record endpoint and graph behavior in `backend/docs/` and the significant orchestration decision in `docs/decisions/`. Record check results in this plan, then open the workflow's draft pull request against `main`.
- **Validation** Check the final diff for scope and contract consistency. Verify that test results cover every acceptance criterion below.
- **Result** The locked uv environment synced and all 10 backend tests passed. Python compilation, OpenAPI response registration, provider graph construction, documentation links, and whitespace checks passed. Live OpenAI and Tavily requests were skipped because their API keys were unavailable.

## Acceptance coverage

| Approved requirement | Validation step |
| --- | --- |
| Valid UTF-8 SSE responses and validation before streaming | S1, S4 |
| Four-message extraction window and edits grounded in the latest user message | S2 |
| Multiple changed fields, unchanged values, and ambiguous references | S2 |
| Brazil scope, destination display, date and transport rules, activity formatting, and experience and budget statuses | S2, S3 |
| Updated plan in the assistant and plan events delivered independently of reply generation | S3, S4 |
| Turns with no changes and support for either order of plan events and reply text | S4 |
| Tool lifecycle pairing, three-search cap, and source footer | S3, S4 |
| Exactly one final `done`, supported payloads only, and preservation of reply order and whitespace | S4 |

## Risks and validation notes

A buffered HTTP test client can hide streaming timing. Validate delivery with a gated async producer at the response boundary or a loopback HTTP test. Use the provider smoke check to verify actual tool calls, extraction, and source formatting. Report it as unavailable if credentials are missing.
