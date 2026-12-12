export async function POST(request: Request) {
  try {
    const backendUrl = process.env.ATLAS_BACKEND_URL || "http://127.0.0.1:8000";
    const upstream = await fetch(new URL("/workspace/chat", backendUrl), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "text/event-stream",
      },
      body: await request.text(),
      cache: "no-store",
      signal: request.signal,
      redirect: "error",
    });

    const headers = new Headers({ "Cache-Control": "no-store" });
    const contentType = upstream.headers.get("Content-Type");
    if (contentType) headers.set("Content-Type", contentType);

    return new Response(upstream.body, { status: upstream.status, headers });
  } catch {
    return Response.json(
      { message: "Atlas is unavailable right now. Please try again." },
      { status: 502 },
    );
  }
}
