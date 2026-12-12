# Development Workflow

## Overview

This workflow applies to tasks that change code in `backend/` or `frontend/`, including any related documentation in the same task. For documentation-only and other tasks without backend or frontend code changes, follow the user's directions. These tasks may stay on the current branch.

The workflow promotes collaborative decision-making, specification-driven development, structured planning, autonomous execution, and continuous documentation.

Tasks covered by this workflow must go through five phases:

1. Specification
2. Planning
3. Implementation
4. Documentation
5. Refinement

Each phase has a distinct purpose, responsibilities, expected outputs, and completion criteria.

## General Principles

- Understand the problem before proposing a solution.
- Treat the developer as a collaborator and decision-maker, not merely a source of instructions.
- Challenge assumptions constructively and identify opportunities for improvement.
- Use existing project documentation as the source of truth.
- Respect the responsibilities and boundaries of each application.
- Prefer simple, maintainable solutions over unnecessary abstractions and premature optimizations.
- Never silently make significant product, design, or architectural decisions.
- Parallelize independent work whenever possible.
- Keep implementations traceable, testable, and documented.
- Avoid introducing changes outside the approved task scope.

## Task Artifacts

Each task covered by this workflow must have a dedicated directory containing its specification and implementation plan.

```text
docs/
└── tasks/
    └── <task-name>/
        ├── spec.md
        └── plan.md
```

Use `<number>_<short-name>` for each new task directory. Start the repository-wide sequence at `01`, increment the identifier by one for each new task, and use at least two digits. Use a short, descriptive kebab-case name and omit the `atlas-` prefix. For example, use `docs/tasks/01_shadcn-dependency/` for the first task and `docs/tasks/02_pages-layout/` for the next.

The specification defines what must be implemented, while the plan defines how it will be implemented.

These files must be maintained throughout the task lifecycle and provide traceability between the original requirements, technical decisions, and final implementation.

Record approved refinements in `docs/tasks/<task-name>/refinement.md` alongside the specification and plan.

## Phase 1 — Specification

### Objective

Understand the task, explore its possibilities, and establish a clear definition of what must be implemented before making technical decisions.

### Agent Responsibilities

During this phase, the agent must act as a collaborative product and problem-solving partner.

The agent must:

- Read relevant project documentation and inspect existing implementations.
- Research the problem and its context when necessary.
- Understand the motivation behind the task.
- Identify relevant use cases and user journeys.
- Ask questions to clarify requirements, expectations, and constraints.
- Challenge assumptions and propose alternative approaches.
- Identify edge cases and potentially overlooked scenarios.
- Explore opportunities to improve the proposed experience.
- Establish the boundaries of the task.
- Define observable and verifiable acceptance criteria.

The agent should explain the reasoning behind its suggestions and discuss trade-offs with the developer rather than simply collecting requirements.

Questions should be purposeful and based on existing knowledge. The agent must not ask for information that is already available in the repository or project documentation.

### Specification File

The result of this phase is a `spec.md` file.

The specification should contain the following sections, when applicable:

- **Overview:** A concise description of the task.
- **Problem and Motivation:** Why the task is necessary.
- **Objectives:** What the task aims to accomplish.
- **Scope:** What is included and excluded.
- **Use Cases:** The scenarios the implementation must support.
- **Requirements:** Expected functionality and constraints.
- **Behavior:** Expected interactions, states, and responses.
- **Edge Cases:** Exceptional or alternative scenarios.
- **Acceptance Criteria:** Conditions that determine whether the task is complete.
- **Open Questions:** Relevant decisions that remain unresolved.

The specification should focus on expected behavior and outcomes rather than implementation details.

### Completion Criteria

This phase is complete when:

- The problem and objectives are understood.
- The task scope and requirements are defined.
- Blocking product and behavioral questions are resolved.
- Acceptance criteria are established.
- The specification has been reviewed and explicitly approved by the developer.
- The approved `spec.md` has been committed to the task branch after approval.

The agent must finish this phase before starting planning.

## Phase 2 — Planning

### Objective

Translate the approved specification into a technically sound, actionable implementation plan.

### Agent Responsibilities

During this phase, the agent must act as a technical collaborator and solution architect.

The agent must:

- Review the approved specification.
- Inspect the existing architecture, codebase, and relevant documentation.
- Follow the applicable instructions defined in `AGENTS.md`.
- Evaluate possible implementation approaches.
- Explain relevant technical trade-offs.
- Identify affected components, modules, and application layers.
- Separate frontend and backend responsibilities.
- Identify communication contracts required between applications.
- Identify dependencies between implementation steps.
- Determine which steps can be executed in parallel.
- Define a testing and validation strategy.
- Identify technical risks and potential limitations.
- Estimate the necessary scope of changes without introducing unrelated work.

When a meaningful technical decision is required, the agent must present the available alternatives, explain their advantages and disadvantages, provide a recommendation, and request the developer's approval.

Routine implementation details that do not materially affect the approved approach may be delegated to the agent.

### Implementation Strategy

The implementation must be divided into small, focused, and independently verifiable steps.

Each step must define:

- A unique identifier.
- A clear objective.
- The affected application or layer.
- Dependencies on other steps.
- Whether it can be executed in parallel.
- The expected changes.
- Validation criteria.

Frontend and backend implementations should be planned independently whenever possible.

When both applications depend on a shared contract, that contract must be established before their dependent implementation steps begin.

### Plan File

The result of this phase is a `plan.md` file containing the complete implementation strategy.

The plan must be detailed enough for another agent to execute the task without repeating the specification or planning phases.

The plan is a living document and must be updated throughout implementation.

A recommended structure is provided in the Plan Template section of this document.

### Completion Criteria

This phase is complete when:

- The technical approach is defined.
- Significant technical decisions are approved.
- Implementation steps and dependencies are documented.
- Parallelizable work is identified.
- The validation strategy is established.
- Every acceptance criterion from the specification is covered by the plan.
- The plan has been reviewed and explicitly approved by the developer.
- The approved `plan.md` has been committed to the task branch after approval.

The agent must finish this phase before starting implementation.

## Phase 3 — Implementation

### Objective

Execute the approved implementation plan and deliver a complete, tested, and reviewable implementation.

### Branch Management

Before creating or modifying task files, including `spec.md` and `plan.md`, the agent must:

- Verify the current repository state.
- Create the dedicated task branch from `main`.
- Ensure existing uncommitted changes are preserved.

Use `<type>/<task-name>` for the branch. Choose a type that reflects the change and use the same numbered name as the task directory.

Examples:

- `feat/01_shadcn-dependency`
- `feat/02_pages-layout`
- `fix/03_chat-streaming`
- `refactor/04_agent-state`

The approved task artifacts must be included in the task branch.

The agent must make backend and frontend code changes on the dedicated task branch.

### Plan Execution

The agent must follow the approved implementation plan and respect the dependencies defined between steps.

For each implementation step, the agent must:

1. Update the step status to `IN_PROGRESS`.
2. Execute the expected changes.
3. Run the relevant validation checks.
4. Record relevant implementation notes and validation results.
5. Update the step status to `COMPLETED` after successful validation.
6. Create an atomic commit when a coherent unit of work is complete.

A step must not be marked as completed solely because its code has been written.

### Parallel Execution

Independent steps marked as parallelizable must be executed concurrently whenever the available tools support parallel execution.

Parallel execution must:

- Respect the dependencies defined in the plan.
- Avoid conflicting modifications to shared files.
- Preserve established communication contracts.
- Maintain clear ownership of implementation steps.
- Validate changes after integration.

When concurrent execution is unavailable or would introduce conflicts, the agent must execute the affected steps sequentially and document the reason.

### Plan Deviations

The agent must not silently deviate from the approved plan.

Minor adjustments that preserve the approved requirements and technical approach may be made autonomously, provided they are documented in the plan.

When an unexpected issue requires a significant change to the scope, architecture, communication contracts, dependencies, or expected behavior, the agent must:

1. Mark the affected step as `BLOCKED`.
2. Explain the issue and its implications.
3. Present possible solutions and their trade-offs.
4. Recommend an approach.
5. Obtain the developer's approval.
6. Update the specification or plan as necessary before resuming the affected work.

Unaffected independent steps may continue when doing so does not constrain the pending decision.

### Commit Strategy

Changes must be organized into small, atomic commits.

Each commit should:

- Represent a single coherent change.
- Have a clear and descriptive message.
- Avoid including unrelated modifications.
- Leave the repository in a consistent state.
- Include relevant tests when applicable.

Commits should represent meaningful units of work rather than individual file changes or arbitrary implementation milestones.

### Validation

Before concluding the implementation, the agent must:

- Verify every acceptance criterion defined in the specification.
- Ensure all implementation steps are completed.
- Run relevant unit and integration tests.
- Run applicable linting, formatting, type-checking, and build checks.
- Review the complete changeset for unintended modifications.
- Verify consistency between frontend and backend contracts.

The agent must report checks that could not be executed, including the reason and any resulting limitations.

The agent must never claim that a validation check passed without executing it successfully.

### Completion Criteria

This phase is complete when:

- The approved implementation is delivered.
- All acceptance criteria are verified.
- Implementation steps and validation results are recorded.
- The changes are organized into atomic commits.

## Phase 4 — Documentation

### Objective

Ensure that relevant project knowledge remains accurate, consistent, and accessible to future developers and AI agents.

### Agent Responsibilities

The agent must review the completed implementation, specification, plan, and technical decisions to identify documentation that must be created or updated.

The agent must document every significant addition introduced by the implementation, including application pages, API endpoints, AI graphs, and other components of comparable importance. Create or update the relevant project documentation to explain each addition's purpose and behavior and, where applicable, how to use it.

Documentation must reflect the implementation presented for refinement.

Depending on the task, the agent must review and update:

| Documentation                                | Location                     |
| -------------------------------------------- | ---------------------------- |
| Product requirements and behavior            | `docs/product/`              |
| Design system and page specifications        | `frontend/DESIGN.md`         |
| Frontend and backend communication contracts | `docs/contracts/`            |
| Architectural and technical decisions        | `docs/decisions/`            |
| Application architecture                     | `docs/architecture.md`       |
| API endpoints and AI graph behavior          | `backend/docs/`              |
| Agent instructions                           | Applicable `AGENTS.md` files |
| Project overview and structure               | `README.md`                  |

Only documentation affected by the task should be modified.

### Decision Documentation

Significant architectural and technical decisions must be recorded in `docs/decisions/`.

A decision record should describe:

- The context that motivated the decision.
- The alternatives considered.
- The selected approach.
- The reasoning behind the decision.
- Relevant trade-offs and consequences.

Routine implementation details do not require individual decision records.

### Documentation Principles

- Keep documentation concise and purposeful.
- Avoid duplicating information across multiple documents.
- Prefer references to existing documentation when appropriate.
- Keep permanent documentation independent from individual task histories.
- Remove or update outdated information.
- Document why significant decisions were made, not only what was implemented.

Task specifications and plans provide historical context, while permanent project documentation describes the current state of the system.

### Draft Pull Request

After committing the documentation changes, the agent must push the task branch and create a draft pull request in the GitHub repository with `main` as the base branch. Keep the pull request in draft until the developer gives overall task approval in the refinement phase.

The draft pull request must contain a descriptive title and a description covering:

- Context and motivation.
- Summary of implemented changes.
- References to the specification and implementation plan.
- Relevant technical decisions.
- Validation and testing results.
- Known limitations or remaining issues.

If GitHub access or the required permissions are unavailable, the agent must report the blocker and provide the proposed pull request title and description.

### Completion Criteria

This phase is complete when:

- Relevant documentation reflects the implementation presented for refinement.
- Significant technical decisions are recorded.
- Outdated or conflicting information is resolved.
- Documentation changes are committed to the task branch.
- The draft pull request includes the documentation commits.
- The draft pull request title and description reflect the current state of the task.

## Phase 5 — Refinement

### Objective

Give the developer an opportunity to review the implementation, request adjustments, and approve the overall task before the pull request is marked ready for review.

### Adjustment Review and Approval

The agent must present the current result, ask for overall task approval, and actively invite the developer to request adjustments. For each requested adjustment, the agent must implement it, run the relevant checks, and present the result for review. Keep the adjustment uncommitted until the developer approves it.

An adjustment presented for review is approved when the developer confirms that it is satisfactory, moves on to discussing another adjustment, or approves the overall task.

### Recording and Committing Adjustments

For each approved adjustment, the agent must:

1. Append one line to `docs/tasks/<task-name>/refinement.md`, creating the file on the first approved adjustment. Use the format `<short-name>: <change-summary-with-before-and-after>`.
2. Review the documentation for anything affected by the adjustment and update it where needed.
3. Make one atomic commit containing the adjustment's code changes, its new refinement entry, and any related documentation updates. Push the commit to the task branch.
4. Check the draft pull request title and description and update them if the adjustment affects either.

Example entries follow.

```text
Header top padding: increased from 4px to 8px.
Card X background color: changed from #000000 to #ff0000.
Content text: the entire sentence was reformulated from "<old-text>" to "<new-text>".
```

### Completion Criteria

This phase is complete when:

- The developer has approved the overall task.
- All approved adjustments are recorded and committed, and the draft pull request reflects those commits.
- The agent has marked the draft pull request ready for review after overall approval and after publishing any remaining approved adjustments.

The agent must not merge its own pull request. If GitHub access or the required permissions are unavailable, the agent must report the blocker.

## Plan Template

The following structure should be used as a starting point for implementation plans.

```markdown
# Implementation Plan — <Task Name>

## Specification

[Task Specification](./spec.md)

## Overview

Brief description of the implementation strategy.

## Technical Approach

### Backend

Describe backend responsibilities and changes.

### Frontend

Describe frontend responsibilities and changes.

### Contracts

Describe shared interfaces and communication
contracts, when applicable.

## Technical Decisions

### <Decision Title>

- Context:
- Alternatives considered:
- Selected approach:
- Rationale:

## Implementation Steps

### S1 — <Step Name>

- Status: PENDING
- Area: Backend / Frontend / Shared / Infrastructure
- Dependencies: None
- Parallelizable with: None

#### Objective

Describe the purpose of this step.

#### Changes

- Describe expected changes.

#### Validation

- Describe how the step will be validated.

#### Implementation Notes

Record relevant findings, adjustments, and
validation results during implementation.

### S2 — <Step Name>

Repeat the previous structure for each step.

## Acceptance Criteria

- [ ] <Criterion from specification> — S1
- [ ] <Criterion from specification> — S2

## Risks and Limitations

Describe identified risks and limitations.

## Deviations

Record approved changes to the original plan.

## Final Validation

- [ ] Acceptance criteria verified
- [ ] Relevant tests executed
- [ ] Linting and type checking executed
- [ ] Build checks executed, when applicable
- [ ] Application contracts verified, when applicable

## Pull Request

- Branch:
- Pull request:
- Validation summary:
- Known limitations:
```

### Step Statuses

| Status        | Description                                                               |
| ------------- | ------------------------------------------------------------------------- |
| `PENDING`     | The step has not been started.                                            |
| `IN_PROGRESS` | The step is being implemented.                                            |
| `BLOCKED`     | The step cannot proceed due to a dependency, issue, or pending decision.  |
| `COMPLETED`   | The step has been implemented and validated.                              |
| `SKIPPED`     | The step is no longer necessary, with the reason documented and approved. |

## Workflow Summary

| Phase          | Agent Role                           | Output                                                | Approval                              |
| -------------- | ------------------------------------ | ----------------------------------------------------- | ------------------------------------- |
| Specification  | Product and problem-solving partner  | `spec.md`                                             | Required                              |
| Planning       | Technical collaborator and architect | `plan.md`                                             | Required                              |
| Implementation | Software engineer                    | Tested implementation and atomic commits              | Significant plan deviations only      |
| Documentation  | Knowledge maintainer                 | Documentation commits and a draft pull request        |                                       |
| Refinement     | Implementation and review partner    | Approved adjustment commits and a PR ready for review | Per adjustment and for the whole task |

The agent is expected to be proactive during discovery, collaborative during decision-making, autonomous during approved execution, and thorough during documentation.

A task is considered delivered when all five phases are complete and the pull request is ready for review. It is considered accepted when the developer reviews and merges the pull request.
