# Implementation plan for the Atlas landing page

[Approved specification](./spec.md)

## Approach

Use Next.js App Router pages within the existing Atlas shell. Keep both pages as Server Components and use `next/link` for the CTA so it has native link semantics and supports client navigation. The change needs no backend or API contract updates.

## S1 — Landing page and workspace destination

- **Status** PENDING
- **Area** Frontend
- **Dependencies** None
- **Parallel work** The two page components can be edited independently. Verify navigation after both are in place and commit them together so the CTA ships with its destination.

### Changes

- Replace the welcome heading in `frontend/app/page.tsx` with a centered hero. Use a large, regular-weight `h1`, smaller supporting copy with an explicit break between sentences, and a primary link styled as a button.
- Use the shared sand background and system primary colors. Derive the terracotta heading color from the existing accent and foreground tokens if needed to meet contrast. Keep the CTA within the available width on narrow screens and give it a visible keyboard focus style.
- Add `frontend/app/workspace/page.tsx` with the single centered message from the spec. Add an empty `frontend/app/@subtitle/workspace/page.tsx` so client navigation clears any prior route subtitle.

### Validation

- Run `npm run lint` and `npm run build` from `frontend/` and review the diff for unrelated changes.
- Inspect both routes in a browser at narrow and wide widths against `frontend/DESIGN.md`. Verify copy, centering, wrapping, horizontal overflow, text contrast, and CTA colors and focus. Confirm the CTA reaches `/workspace` by click and keyboard and that a direct visit renders the same message.

## S2 — Documentation and draft pull request

- **Status** PENDING
- **Area** Documentation
- **Dependencies** S1
- **Parallel work** None

Record validation results here and update permanent documentation if implementation changes an existing convention. Push the task branch and open a draft pull request targeting `main`.
