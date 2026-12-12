# Workspace chat backend

`POST /workspace/chat` handles one turn. See the [HTTP request contract](../../docs/contracts/workspace_chat.md) and the [SSE event contract](../../docs/contracts/events_streaming.md).

Set `OPENAI_API_KEY` and `TAVILY_API_KEY` in the backend process environment. The route initializes `gpt-4o-mini`, Tavily, and its compiled graph on the first valid workspace chat request. The health endpoint works without these settings. The deployment is internal.

## Turn execution

1. The update node sends the current plan and up to four recent messages to the structured extractor. It validates and formats proposed edits before applying them.
2. The update node fans out to the plan event and assistant nodes. The frontend can receive plan changes while the assistant is generating a reply. Event order between the branches can vary.
3. The assistant may loop through Tavily. Each turn permits at most three searches. Replies use Markdown and end with a focused follow-up question, with an **Information sources** list before the question when source URLs were used.
4. The SSE adapter sends `done` once the graph and event stream complete. A runtime failure or disconnect can close the stream before `done`. Automatic retries and runtime recovery are outside v1 scope.

The client sends the plan and conversation with each turn. Graph state and the search budget belong to that turn.

## Brazilian city lookup

The graph validates proposed city and UF pairs against `app/graphs/workspace_chat/data/brazilian_cities.json`. The file contains municipality names grouped by UF from the [IBGE Localidades API municipalities endpoint](https://servicodados.ibge.gov.br/api/v1/localidades/municipios), captured on December 10, 2026. The city lookup uses the bundled file during requests.
