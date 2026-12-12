# Atlas repository instructions

## Scoped Instructions

Before working on any directory, locate and read all
applicable AGENTS.md files along its directory hierarchy.

- Follow the [backend instructions](backend/AGENTS.md) for changes under `backend/` and the [frontend instructions](frontend/AGENTS.md) for changes under `frontend/`.
- For backend tasks, read backend/AGENTS.md.
- For frontend tasks, read frontend/AGENTS.md.
- For cross-stack tasks, read both files.

More specific instructions take precedence over general
instructions within their respective scopes.

## Environment Files

- Among dotenv files, read only files named `.env.example`.
- Never read, search, print, or expose the contents of other dotenv files,
  including `.env`, `.env.local`, and `*.env`. This applies to tools, commands,
  scripts, and their output. Use `.env.example` for variable names and setup instructions.

## Development Workflow

- For tasks that change code in `backend/` or `frontend/`, read and follow [workflow.md](workflow.md) before starting work. This applies to the whole task, including related documentation.
- For documentation-only and other tasks without backend or frontend code changes, follow the user's directions. These tasks may stay on the current branch.
- In the task handoff, list the checks you ran, their results, and any checks you could not run.

## Architecture and Contracts

- Use the [architecture guide](docs/architecture.md) to identify which application or documentation area owns a change.
- Keep shared API and streaming contracts in `docs/contracts/`. When a contract changes, update the contract and its affected implementations together.
- Record significant architectural decisions in `docs/decisions/`. Include the reason for each decision and its consequences.

## Frontend Design

- When [the frontend design guide](frontend/DESIGN.md) changes, update affected frontend pages in the same change so they follow the revised guidance.

## Git Branches and Commits

- For tasks that change code in `backend/` or `frontend/`, create or switch to a dedicated Git branch before making changes. Follow the [branch management rules](workflow.md#branch-management).
- Use the same sequentially numbered, descriptive name for the task directory and the part of the branch name after the type prefix. Follow the [task naming rules](workflow.md#task-artifacts).
- Always create task branches from `main` and use `main` as the base branch for pull requests.
- Always make atomic commits. Each commit must contain one coherent change and leave the repository in a consistent state.
- Always use Conventional Commits for commit messages. Use `type(scope): description`, with the scope optional.
