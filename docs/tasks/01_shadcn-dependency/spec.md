# Initialize shadcn/ui in the Atlas frontend

## Overview

Set up shadcn/ui in the existing Next.js frontend so Atlas can add shared UI components as features are developed.

## Requirements

- Configure Tailwind CSS and initialize shadcn/ui in `frontend/` using npm and the existing `@/*` import alias.
- Use the documented Atlas palette for the corresponding base theme tokens. Keep the existing home route and its content.
- Limit the setup to the UI foundation. Add application components as their features require them.

## Acceptance criteria

- `frontend/` contains the dependencies, lockfile, styles, and shadcn/ui configuration required to add components.
- The frontend passes `npm run lint` and `npm run build`.
- The existing home route renders at narrow and wide viewport sizes with the configured Atlas background and foreground.
