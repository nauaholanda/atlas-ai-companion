# Workspace chat endpoint

`POST /workspace/chat` processes one travel-planning turn. The client sends the conversation and current plan, and receives a stream of plan changes, search activity, and assistant text. The client applies plan changes to its snapshot and sends the updated snapshot with the next turn.

[Router implementation](../../app/routers/workspace_chat.py) · [Graph reference](../graphs/workspace-chat.md) · [Shared HTTP contract](../../../docs/contracts/workspace_chat.md)

## Request

Send a JSON object with the following properties.

| Property | Expected input |
| --- | --- |
| `messages` | At least one message in chronological order, with the oldest first. Each message has a `role` of `user` or `ai` and nonblank string `content`. The final message must have role `user`. |
| `plan` | A snapshot with all five keys. Use `destination`, `experiences`, `period`, `transport`, and `budget`. Each field has a string `value` and a `status` of `TBD`, `EXPLORING`, or `DECIDED`. An empty field uses `TBD` with an empty string. |

The request, message, and plan models reject extra properties. Invalid bodies receive HTTP `422` with JSON validation details before the graph starts.

```json
{
  "messages": [
    {"role": "user", "content": "Let's go with Fortaleza."}
  ],
  "plan": {
    "destination": {"status": "TBD", "value": ""},
    "experiences": {"status": "TBD", "value": ""},
    "period": {"status": "TBD", "value": ""},
    "transport": {"status": "TBD", "value": ""},
    "budget": {"status": "TBD", "value": ""}
  }
}
```

## Response

A valid turn that starts streaming returns HTTP `200` with `Content-Type: text/event-stream` and `Cache-Control: no-cache`. Each UTF-8 SSE frame has an event name, one JSON data line, and a blank line.

| Event | How to use it |
| --- | --- |
| `on_plan_update` | Replace the named plan field with the supplied `status` and `value`. The event contains the whole field. |
| `on_chat_model_stream` | Append `chunk` to the current assistant reply and preserve its whitespace. |
| `on_tool_start` and `on_tool_end` | Update the search indicator using the matching `call_id`. |
| `done` | Mark the turn complete. This is the final event of a successful stream and has an empty JSON object as its payload. |

Plan and reply events can arrive in either order. Process complete SSE frames as they arrive. A stream that closes before `done` is interrupted in v1. The shared contract defines `error` for future explicit runtime error handling.

```text
event: on_plan_update
data:{"field":"destination","status":"DECIDED","value":"Fortaleza - CE"}

event: on_chat_model_stream
data:{"chunk":"Fortaleza it is."}

event: done
data:{}

```

[Shared SSE contract](../../../docs/contracts/events_streaming.md)

## Backend configuration

Provide `OPENAI_API_KEY` and `TAVILY_API_KEY` in the backend process environment. The provider clients and compiled graph initialize lazily on the first valid chat request. The health endpoint runs independently of provider configuration. For local development, run `uv run --env-file .env fastapi dev` from `backend/`.

[Environment template](../../.env.example) · [Dependency initialization](../../app/dependencies.py)
