# Atlas

An AI-powered companion for planning and organizing temporary stays.

## Overview

Atlas helps people explore, plan, and organize temporary stays in places they want to experience living in. It is designed primarily for digital nomads, but can also support remote workers, slow travelers, and anyone interested in spending time somewhere new.

Rather than focusing on tourism or bookings, Atlas acts as a conversational advisor, helping users explore possibilities, compare options, and make smarter decisions about their next stay.

## The Problem

Planning a temporary stay involves more than choosing a destination. People need to consider factors such as transportation, dates, budget, accommodation, local experiences, and the kind of lifestyle they want to have.

These decisions are often scattered across different platforms, notes, and conversations. It can be difficult to connect all the information and understand what still needs to be decided.

Atlas aims to bring this process together in a single workspace, supported by an AI assistant that helps users think through their plans.

## Core Experience

The application is organized around two main stages:

1. **Planning Wizard:** A guided flow that collects the initial context of the stay.
2. **Planning Workspace:** A dedicated environment where users can interact with an AI assistant and organize their decisions.

### Planning Wizard

A guided wizard collects the key details of a stay, including destination, transportation preferences, dates, monthly budget, and desired experiences. It also accommodates undecided destinations and flexible dates.

Once completed, the user enters the planning workspace.

### Planning Workspace

The workspace combines an AI-powered conversational assistant with a checklist for organizing the stay.

The assistant acts as a travel and lifestyle advisor, helping users explore destinations, evaluate possibilities, and make informed decisions.

The checklist keeps track of the planning process through three categories:

- **Decided:** Items for which a decision has already been made.
- **TBD:** Items that still need a decision.
- **Exploring:** Items currently being researched or considered.

This allows users to keep track of their progress while continuing to explore their options through conversation.

## MVP Scope

The initial version focuses on the core planning experience:

- A guided planning wizard.
- A dedicated planning workspace.
- An AI-powered conversational assistant.
- A checklist to organize decisions and ongoing research.
- Streaming communication between the frontend and backend.

The MVP does not include:

- User authentication.
- Persistent data storage.
- Multiple planning sessions.
- Booking accommodations or transportation.
- Reservations or other external bookings.
- Expense and payment management.
- External calendar integrations.
- Multiple users collaborating on the same stay.

## Future Capabilities

The project may evolve to include additional capabilities beyond the initial MVP, such as:

- User authentication and persistent planning data.
- Managing multiple stays.
- Booking and reservation integrations.
- Expense tracking and budget management.
- External calendar integrations.
- Collecting information about the number of travelers and whether children are included.

These are potential future extensions rather than commitments for the initial release.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI |
| AI Orchestration | LangGraph |
| Model Provider | OpenAI API |

## Architecture

Atlas is structured as a monorepo containing two independent applications:

- **Frontend:** Responsible for the user interface, interactions, and communication with the backend.
- **Backend:** Responsible for API endpoints, AI agent orchestration, and integration with external services.

The frontend communicates with the backend through HTTP requests and streaming events, allowing the assistant to provide responses incrementally and expose relevant updates to the workspace.

Further architectural details and implementation decisions are documented in the `docs/` directory.

## Repository Structure

```text
atlas-ai-companion/
├── backend/
│   ├── app/
│   ├── docs/
│   ├── tests/
│   └── AGENTS.md
│
├── frontend/
│   ├── app/
│   ├── public/
│   ├── tests/
│   ├── DESIGN.md
│   └── AGENTS.md
│
├── docs/
│   ├── product/
│   ├── contracts/
│   ├── decisions/
│   ├── tasks/
│   └── architecture.md
│
├── AGENTS.md
├── README.md
└── workflow.md
```

See [Architecture](docs/architecture.md) for repository responsibilities and [Development Workflow](workflow.md) for the task lifecycle.

## Documentation

Project documentation is organized into the following areas:

- Product overview, features, and assistant behavior live in `docs/product/`.
- Design system, navigation, and page specifications live in [`frontend/DESIGN.md`](frontend/DESIGN.md).
- Communication contracts between the applications live in `docs/contracts/`.
- Architectural and technical decisions live in `docs/decisions/`.
- Task specifications and implementation plans live in `docs/tasks/`.
- API endpoint specifications and AI graph documentation live in `backend/docs/`.

These documents serve as the source of truth for product behavior, technical requirements, and implementation guidelines.

## Run locally

Start the Next.js frontend with npm.

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000 to see Atlas.

In a second terminal, start the FastAPI backend with uv.

```sh
cd backend
uv run fastapi dev
```

Send a GET request to http://127.0.0.1:8000/health to check the backend. It returns `{"status":"ok"}`.

Open `/workspace` in the frontend to use the [planning workspace](docs/product/features/workspace/page.md). Set `OPENAI_API_KEY` and `TAVILY_API_KEY` on the backend process for live chat. The Next.js server uses `http://127.0.0.1:8000` for chat by default. If FastAPI runs at another address, set `ATLAS_BACKEND_URL` in `frontend/.env` or in the Next.js server environment. See [frontend/.env.example](frontend/.env.example).

## Project Status

Atlas is currently under development. The initial focus is on establishing the application architecture and implementing the core planning experience.
