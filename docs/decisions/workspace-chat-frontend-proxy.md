# Route workspace chat through Next.js

The workspace runs in the browser and FastAPI is an internal service. Keep a same-origin entry point at `POST /api/workspace/chat` in Next.js. The Route Handler reads `ATLAS_BACKEND_URL` at runtime, sends the request to `/workspace/chat` on FastAPI, and returns the upstream response body as a stream. FastAPI owns request validation and the event contract.

A browser calling FastAPI directly would need a publicly reachable backend URL and a CORS policy for the frontend origin. A same-origin Next.js rewrite could forward traffic with less code. The Route Handler gives the application explicit control over runtime destination configuration, cancellation, and how it reports an unreachable backend.

The deployment adds a hop through Next.js. Next.js and any proxy in front of it need to support unbuffered streaming. Deployments must give the Next.js server network access to the configured backend. The same-origin entry point is reachable wherever the workspace is served and shares that deployment's access controls.
