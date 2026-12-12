# Workspace page implementation plan

[Approved specification](./spec.md) · [HTTP contract](../../contracts/workspace_chat.md) · [SSE contract](../../contracts/events_streaming.md)

## Technical approach

Keep the existing `/workspace` Server Component and render a Client Component for the conversation, request lifecycle, and plan. Share the existing Atlas header and design tokens with the landing page. Keep workspace state in memory for the lifetime of the page.

### Chat transport

FastAPI’s deployment is internal and its current application does not configure browser CORS. A direct browser request would require a public backend URL and CORS configuration. A Next.js rewrite would require less code but give the workspace less control over upstream failures and runtime configuration. Use a thin same-origin `POST /api/workspace/chat` Route Handler. It will forward JSON to the existing FastAPI endpoint, preserve the upstream HTTP status and content type, and pass the response body through without buffering. Use a server-only `ATLAS_BACKEND_URL` read at runtime, with `http://127.0.0.1:8000` as the local default. Forward cancellation and return a readable gateway error when the backend is unreachable. Document the server-to-server hop and its deployment consequence in an architectural decision record.

For local development, Next.js can load `ATLAS_BACKEND_URL` from `frontend/.env`. Add `frontend/.env.example` with `ATLAS_BACKEND_URL=http://127.0.0.1:8000` and allow Git to track that template. In a deployed environment, set the same variable on the Next.js server.

### UI components

Use the project’s Radix shadcn configuration to add the relevant transcript, message, tool trace, and composer primitives. Use the documented variants and Atlas tokens, with workspace styles for the specified proportions and animations. Retest registry access during implementation. If access still blocks installation, use any available primitives and implement the missing behavior with scoped workspace components and the existing Atlas tokens. Record any fallback in the validation notes.

## Implementation steps

### S1 — Connect the existing streaming endpoint

- Status `COMPLETED`
- Area: Frontend transport
- Dependencies: Approved plan
- Parallelizable with: S2 after agreeing the module interface

Implement the route handler and a typed browser SSE reader under the workspace route. Parse complete frames in arrival order and decode UTF-8 across network reads. Dispatch tool events by call ID, plan events by field, and append text chunks to a single reply per turn. Distinguish `done`, explicit `error`, and an interruption when the stream closes without a terminal event. Preserve partial conversation and plan state on error. Abort an active request when the workspace unmounts.

Verify status, content type, streaming through the handler, split frames, split multibyte characters, several frames in one read, preserved whitespace, and terminal and interrupted responses using a local mock upstream.

Mock transport checks passed with the Route Handler and SSE reader connected in process. The fixture verified the forwarded path and body, incremental delivery across split UTF-8 and CRLF, interleaved events, exact reply whitespace, terminal and interruption handling, upstream `422`, and gateway `502`. Loopback sockets were unavailable for a deployed two-process check.

### S2 — Build the workspace interface

- Status `COMPLETED`
- Area: Frontend UI
- Dependencies: Approved plan
- Parallelizable with: S1 after agreeing the module interface

Build the desktop 3:1 grid and narrow stacked layout. Give the chat a bounded transcript viewport and place the composer outside it. Use the scroller’s follow and jump behavior. Keep the plan and reset in reading order below chat on narrow screens. Apply the requested message widths, colors, welcome text, user-card transition, busy dots, and search copy. Provide accessible button labels, keyboard focus, readable contrast, and reduced-motion variants.

Group the five fields by status and derive counts from the snapshot. Display the field values for decided and exploring items and join the unset names with commas and a final “and.” Keep reset available during the local greeting. If the user sends before it finishes, show the full greeting immediately and start the turn. Use the complete greeting and chronological nonblank user and assistant messages for history. Keep the send and reset actions disabled from request start through terminal handling. Reset the draft, transcript, plan, and scroll and replay the greeting when reset is activated.

Verify the initial and reset states, all requested copy and visual states, message widths at narrow and wide sizes, keyboard interaction, reduced motion, and the transcript scroll behavior.

The shadcn registry could not be resolved, so the implementation uses scoped React components and Atlas tokens. In Firefox at 1203 × 709 and 390 × 844, the actual workspace component passed layout, composer visibility, scroll follow and jump, greeting, reset, tool states, reply streaming, plan counts and history, and error recovery checks with a browser-side stream fixture. On mobile, the composer stays pinned while viewing the stacked plan. Both sizes also passed a reduced-motion check for the greeting, user message, and status indicators. The light palette’s highlight, muted text, and reset button exceeded 4.5:1 contrast.

### S3 — Verify the integrated page and document it

- Status `BLOCKED`
- Area: Frontend, product documentation, and architecture
- Dependencies: S1 and S2
- Parallelizable with: None

Run `npm run lint`, `npm run build`, and browser checks at wide and narrow viewport sizes. Use a deterministic mock for delayed tokens, overlapping search calls, interleaved plan updates, a subsequent request carrying the revised snapshot, explicit errors, and early disconnects. Report live-provider validation separately based on backend configuration. Review the changes against `frontend/DESIGN.md` and both shared contracts.

Document the page behavior under `docs/product/features/workspace/`, record the transport decision under `docs/decisions/`, and update the local run instructions for the frontend’s backend URL. Record checks and limitations here. Create an atomic implementation commit and publish a draft pull request against `main` after the documentation is committed.

## Acceptance coverage

- [x] Desktop and narrow layout, persistent composer during transcript scrolling, and jump to latest — S2 and S3
- [x] Greeting, user-card animation, busy dots, search state, and token streaming — S1 through S3
- [x] Plan grouping, counts, and next-turn snapshot and history — S1 through S3
- [x] Success, failure, interruption, and reset — S1 through S3

## Validation and publication

Branch `feat/05_workspace-page`. ESLint, TypeScript, Git whitespace checks, and the browser and transport fixtures passed. The standard Next.js build could not open a Turbopack worker socket. An isolated production build succeeded after compiling the same CSS with Tailwind and Lightning CSS before running Next.js. The repository build configuration was left intact.

Live provider calls were outside the verified environment. Publishing the branch and draft pull request is blocked because the environment cannot resolve GitHub.
