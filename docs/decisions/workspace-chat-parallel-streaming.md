# Publish plan updates alongside chat replies

## Context

The workspace should show decisions as soon as they are available. The assistant also needs those same decisions to produce a reply. The client already provides a plan snapshot and conversation on each turn.

## Decision

Apply validated plan edits in a single graph node, then run the plan event and assistant nodes in parallel. Both read the resulting plan. Keep graph state local to each request and reuse the compiled graph. The HTTP adapter publishes the Atlas SSE events and sends the terminal success event after the whole graph finishes.

A sequential alternative would publish plan events before starting the assistant. That would give the frontend a guaranteed first-event order. Parallel execution lets assistant generation begin as soon as state is ready while the plan events are published.

## Consequences

The frontend handles plan and reply events in arrival order. The plan emitter only reads state, so it cannot race the assistant by overwriting plan fields. The adapter waits for both branches before reporting success.
