# Streaming events contract

The backend sends Server-Sent Events (SSE) to the frontend for tool activity, plan updates, streamed assistant text, and turn completion.

## Wire format

The backend must respond with `Content-Type: text/event-stream` and encode the stream as UTF-8. It must send each event using the following template, where `\n` represents a line feed and the final blank line terminates the event.

```text
event: <event-name>\ndata:<event-data>\n\n
```

`<event-name>` must be one of the names below. `<event-data>` must be JSON text representing the event's payload object. Serialize the object on one `data:` line and JSON-escape line breaks inside string values.

## Events

| Event name | When the backend sends it | Payload |
| --- | --- | --- |
| `on_tool_start` | The model called a tool and the call is processing. | `tool_name` (string), `call_id` (string) |
| `on_tool_end` | A previously started tool call has finished processing. | `tool_name` (string), `call_id` (string) |
| `on_plan_update` | The model detected a change in the plan state. | `field` (one of `destination`, `experiences`, `period`, `transport`, `budget`), `status` (one of `DECIDED`, `TBD`, `EXPLORING`), `value` (string) |
| `on_chat_model_stream` | The model produced an assistant response token. | `chunk` (string) |
| `done` | The turn completed successfully and all preceding events have been sent. | Empty object `{}` |
| `error` | The backend reports a failure that ends the turn. Reserved for explicit runtime error handling. | `message` (user-facing string) |

The backend must send each event as it occurs. Send `on_tool_start` when the tool call begins and `on_tool_end` when it finishes, using the same `tool_name` and `call_id` in both events. The `call_id` identifies the individual invocation when the same tool is called more than once. Tool results stay on the backend, where the model can use them to generate the streamed response.

Send exactly one `done` event for a successful turn. Each stream carries at most one terminal event, and a terminal event is always the last event before the stream closes. A connection can close before either terminal event arrives. In workspace chat v1, runtime failures can end the stream without an `error` event.

## Frontend consumption

The frontend must process complete SSE events in stream order and update the UI as each event arrives. Network reads can split an event or contain multiple events, so the frontend must use SSE framing to determine when an event is complete. For each event, it must parse the `data` value as JSON and dispatch using the `event` name.

- For `on_tool_start`, mark the tool call identified by `call_id` as in progress.
- For `on_tool_end`, mark the matching tool call as finished.
- For `on_plan_update`, apply the supplied `status` and `value` to the plan field identified by `field`.
- For `on_chat_model_stream`, append `chunk` to the current assistant response in arrival order, preserving whitespace.
- For `done`, mark the turn as complete.
- For `error`, mark the turn as failed and use the supplied message.
- If the connection closes before a terminal event arrives, mark the turn as interrupted.

## Example stream

```text
event: on_tool_start
data:{"tool_name":"search","call_id":"call_1"}

event: on_tool_end
data:{"tool_name":"search","call_id":"call_1"}

event: on_plan_update
data:{"field":"destination","status":"DECIDED","value":"Fortaleza - CE"}

event: on_chat_model_stream
data:{"chunk":"Fortaleza"}

event: on_chat_model_stream
data:{"chunk":" is next.\n"}

event: done
data:{}

```
