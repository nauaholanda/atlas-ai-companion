# Atlas pages layout implementation plan

[Approved specification](./spec.md)

## Technical approach

Use the Next.js root layout to render one shared header and main content landmark for every Atlas page. Let the main area fill the space below the header, and center `Welcome to Atlas` horizontally and vertically on the home page.

### Route subtitles

- Considered a shared component rendered by each page. That would pass subtitles directly as props and require each route to remember to render the shell.
- Use a Next.js `@subtitle` slot so every page inherits the shell and a route can supply its own subtitle. Render an empty slot on the home route and add an empty fallback for routes without a subtitle. Ensure client navigation clears the label when leaving a titled route and that unmatched URLs still return a 404.

### Header styling

- Use existing Tailwind spacing and typography utilities for the 16px page inset, 8px content padding, and 24px wordmark. Set both supporting labels to 14px.
- Use the existing foreground token at 80% opacity for both supporting labels. The current muted token yields approximately 3.59:1 on the sand background. The proposed treatment yields approximately 5.41:1 and preserves the shared palette.
- Group the wordmark and subtitle and allow the tagline to wrap as a unit while keeping it right-aligned.

## Implementation steps

### S1 — Implement and verify the shared layout

- Status is COMPLETED.
- Area is the Next.js frontend. There are no dependencies or parallel implementation steps.
- Add the shared header, subtitle slot, and main landmark. Replace the home placeholder with a centered `Welcome to Atlas` heading. Apply centering only to home page content.
- Run `npm run lint` and `npm run build` in `frontend/`.
- Check the home page in a browser at 320px and 1440px. Verify header text and alignment, centering of the welcome heading, computed spacing and type sizes, contrast, and absence of horizontal overflow. Use a temporary titled route in a disposable checkout to verify subtitle alignment, wrapping, and clearing after client navigation. Check that an unknown URL returns a 404.

Next.js strict route matching rejected the catch-all subtitle slot because the application only has a home route. The shared fallback renders nothing on full loads, and a matching empty subtitle page clears the slot during client navigation. Temporary titled and untitled routes verified this behavior without adding application routes. Chrome measured supporting text contrast at approximately 5.39:1.

### S2 — Update the design guide

- Status is COMPLETED.
- Area is frontend documentation. This step depends on S1 and cannot run in parallel with it.
- Document the verified shell behavior in `frontend/DESIGN.md` and record check results here.
- Reviewed the complete diff and verified that the design guide matches the implementation.

## Acceptance criteria

- [x] Home renders one `ATLAS.` wordmark and the exact tagline. A route can supply a subtitle through the shared shell (S1).
- [x] Home renders `Welcome to Atlas` centered horizontally and vertically in the content area (S1).
- [x] Narrow and wide layouts have a 16px outer inset and 8px of top padding on the content (S1).
- [x] The wordmark and subtitle stay grouped. The right-aligned tagline can wrap without horizontal scrolling (S1).
- [x] The wordmark uses the foreground token, and both supporting labels share type size and meet the design guide’s contrast requirement (S1).

## Final validation

- [x] Frontend lint and production build pass.
- [x] Browser checks pass at 320 × 720 and 1440 × 900 in Chrome, including a direct request for an unknown route returning 404.
- [x] The design guide reflects the verified behavior.

## Pull request

Open against `main` from `feat/atlas-pages-layout` with the validation results above.
