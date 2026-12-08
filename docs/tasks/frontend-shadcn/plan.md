# Implementation plan for shadcn/ui

[Approved specification](./spec.md)

## Technical approach

Configure Tailwind CSS v4 with the Turbopack loader recommended by the installed Next.js version. Import the global stylesheet from the root layout and use the existing `@/*` alias for the shadcn/ui configuration. The work is confined to the frontend and its documentation.

Use the official shadcn CLI for the existing project. The CLI generates the configuration and utility together and records the required dependencies. Manual setup gives more control over the initial files, but requires maintaining their compatibility with the component registry. Use Radix as the proposed component base so future component additions use one consistent registry. Base UI is also supported and would generate components with different primitive APIs. Adopt the existing Atlas palette through CSS variables in either case. [shadcn CLI](https://ui.shadcn.com/docs/cli) · [Theming](https://ui.shadcn.com/docs/theming)

## S1 — Configure Tailwind and initialize shadcn/ui

- **Status** `COMPLETED`
- **Area** Frontend
- **Dependencies** None
- **Parallelizable with** None

Install Tailwind and its Turbopack loader with npm. Wire the loader and global stylesheet into the existing app. Initialize shadcn/ui using the existing-project CLI path, review the generated configuration and package changes, and apply the Atlas design palette to the corresponding CSS tokens. Keep the home route content intact. Verify that `npm ls` resolves the dependencies, the configuration points to the actual stylesheet and aliases, and the CLI can resolve a registry component in dry-run mode.

Installed Tailwind CSS 4.3.5 and initialized shadcn/ui 4.24.1 with the Radix Nova preset. Mapped the Atlas palette to the light theme and chose a darker foreground for muted olive and terracotta to give both pairs at least 4.5:1 contrast. Dropped the preset's automatic Geist import and used the existing system sans-serif fallback. `npm ls --depth=0`, configuration checks, and `shadcn add button --dry-run` passed.

## S2 — Validate and document the setup

- **Status** `COMPLETED`
- **Area** Frontend and documentation
- **Dependencies** S1
- **Parallelizable with** None. Lint and build checks can run concurrently after setup.

Run `npm run lint` and `npm run build`. Serve the production build and use Chrome to check `/` at narrow and wide viewport widths, including the Atlas heading and computed background and foreground colors. Review the complete diff and record the results here. Document the selected component base and the trade-off in a decision record. Commit the validated setup and accompanying task files as one Conventional Commit.

`npm run lint` passed. The default Turbopack child-process strategy could not bind its CSS worker port in the local environment. Enabled Next.js's documented worker-thread strategy, and `npm run build` passed with Node 22.23.5. On Node 24.13.1 and newer, Next.js falls back to the child-process strategy to avoid a Node teardown bug. Chrome confirmed the Atlas heading and the expected background and foreground at 390 × 844 and 1440 × 900. The diff review found three Babel transitive patch updates from npm resolution and no existing direct dependency version changes. `git diff --check` passed.

## Acceptance criteria

- [x] Dependencies, lockfile, styles, and shadcn/ui configuration support adding components — S1
- [x] Frontend lint and build pass — S2, using Node 22 for the build
- [x] The existing home route renders with the Atlas palette at narrow and wide viewports — S2

## Pull request

The task branch is `feat/frontend-shadcn`, based on `docs/organize-agent-instructions`. The GitHub repository started empty. Publish the existing local `main` as the default branch and use the instructions branch as the pull request base so the diff shows the shadcn/ui work.
