# Frontend Instructions

## Project Layout

- **`app/`** holds Next.js routes, layouts, and application code.
- **`public/`** holds static assets.
- **`tests/`** holds frontend tests.

## Component Boundaries

- Use Server Components by default. Add `"use client"` where browser APIs, client-side state, or event handlers require a Client Component boundary.

## Design

Follow [DESIGN.md](DESIGN.md) for navigation, page behavior, and design conventions.

For UI component changes, reuse Atlas’s existing shadcn/ui components where they fit and follow `DESIGN.md` when composing or customizing them.

## API Contracts

Use the [shared contracts](../docs/contracts/) for backend request, response, and streaming event definitions.

## Validation

- **UI changes** require checking affected pages against [DESIGN.md](DESIGN.md) at narrow and wide viewport sizes.
- **Frontend code changes** require running `npm run lint` and `npm run build`.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->
