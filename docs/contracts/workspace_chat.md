# Workspace chat HTTP contract

Send a turn to `POST /workspace/chat` as JSON. Each request carries the chronological message history and the client's current plan snapshot.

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

`messages` must include at least one message. Every message has role `user` or `ai` and nonblank string content. The final message has role `user`.

All five plan fields are required. Each field has a string `value` and a `status` of `TBD`, `EXPLORING`, or `DECIDED`. An empty field uses `TBD` with an empty string. Apply each plan event to the current snapshot and send that snapshot on the next turn.

An invalid body receives HTTP `422` with JSON validation details before graph execution. An accepted turn returns HTTP `200` with the [SSE response](./events_streaming.md).
