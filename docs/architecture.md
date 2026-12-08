# Atlas architecture

Atlas is a monorepo with two applications. The Next.js frontend owns the planning wizard, the planning workspace, and their interactions. The FastAPI backend owns the HTTP API, LangGraph orchestration, and integrations such as the OpenAI API. The frontend sends HTTP requests and consumes streaming events from the backend to display assistant responses and workspace updates.

| Path                                          | Responsibility                                                  |
| --------------------------------------------- | --------------------------------------------------------------- |
| `backend/app/`                                | FastAPI application, AI orchestration, and service integrations |
| `backend/docs/`                               | Endpoint specifications and AI graph documentation              |
| `backend/tests/`                              | Backend tests                                                   |
| `frontend/app/`                               | Next.js routes, layouts, and application code                   |
| `frontend/public/`                            | Static assets served by the frontend                            |
| `frontend/tests/`                             | Frontend tests                                                  |
| [`frontend/DESIGN.md`](../frontend/DESIGN.md) | Design conventions, navigation, and page specifications         |
| `docs/product/`                               | Product requirements and assistant behavior                     |
| `docs/contracts/`                             | Shared HTTP and streaming contracts                             |
| `docs/decisions/`                             | Architectural and technical decision records                    |
| `docs/tasks/`                                 | Task specifications and implementation plans                    |
