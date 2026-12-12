export const planFields = {
  destination: "Destination",
  experiences: "Experiences",
  period: "Period",
  transport: "Transport",
  budget: "Budget",
} as const;

export type PlanField = keyof typeof planFields;
type PlanStatus = "DECIDED" | "EXPLORING" | "TBD";
type PlanEntry = { status: PlanStatus; value: string };
export type Plan = Record<PlanField, PlanEntry>;
export type ChatMessage = { role: "user" | "ai"; content: string };

const unset: PlanEntry = { status: "TBD", value: "" };
export const emptyPlan: Plan = {
  destination: unset,
  experiences: unset,
  period: unset,
  transport: unset,
  budget: unset,
};

type ChatEvent =
  | { type: "on_chat_model_stream"; chunk: string }
  | { type: "on_plan_update"; field: PlanField; entry: PlanEntry }
  | { type: "on_tool_start" | "on_tool_end"; name: string; id: string }
  | { type: "done" }
  | { type: "error"; message: string };

const unreadable = "Atlas sent an unreadable response. Please try again.";
const couldNotStart = "Atlas couldn’t start a reply. Please try again.";
const interrupted = "Atlas’s reply was interrupted. You can send another message.";

function readEvent(frame: string): ChatEvent | undefined {
  const lines = frame.split(/\r?\n/);
  const type = lines.find((line) => line.startsWith("event:"))?.slice(6).trim();
  const data = lines.find((line) => line.startsWith("data:"))?.slice(5);
  if (!type || data === undefined) return;

  let payload: unknown;
  try {
    payload = JSON.parse(data);
  } catch {
    throw new Error(unreadable);
  }
  if (typeof payload !== "object" || payload === null) throw new Error(unreadable);
  const fields = payload as Record<string, unknown>;

  switch (type) {
    case "on_chat_model_stream":
      if (typeof fields.chunk === "string") return { type, chunk: fields.chunk };
      break;
    case "on_plan_update": {
      const { field, status, value } = fields;
      if (
        typeof field === "string" && Object.hasOwn(planFields, field) &&
        (status === "DECIDED" || status === "EXPLORING" || status === "TBD") &&
        typeof value === "string"
      ) {
        return { type, field: field as PlanField, entry: { status, value } };
      }
      break;
    }
    case "on_tool_start":
    case "on_tool_end":
      if (typeof fields.tool_name === "string" && typeof fields.call_id === "string") {
        return { type, name: fields.tool_name, id: fields.call_id };
      }
      break;
    case "done":
      return { type };
    case "error":
      if (typeof fields.message === "string") return { type, message: fields.message };
      break;
    default:
      return;
  }

  throw new Error(unreadable);
}

export async function streamChat(
  messages: ChatMessage[],
  plan: Plan,
  signal: AbortSignal,
  onEvent: (event: Exclude<ChatEvent, { type: "done" | "error" }>) => void,
) {
  const response = await fetch("/api/workspace/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages, plan }),
    signal,
  }).catch(() => {
    throw new Error(couldNotStart);
  });

  if (!response.ok || !response.body ||
      !response.headers.get("Content-Type")?.startsWith("text/event-stream")) {
    throw new Error(couldNotStart);
  }

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  const frameEnd = /\r?\n\r?\n/;
  let pending = "";

  try {
    for (;;) {
      const { value, done } = await reader.read().catch(() => {
        throw new Error(interrupted);
      });
      if (done) throw new Error(interrupted);
      pending += value;

      let boundary = frameEnd.exec(pending);
      while (boundary) {
        const event = readEvent(pending.slice(0, boundary.index));
        pending = pending.slice(boundary.index + boundary[0].length);
        if (event?.type === "done") return;
        if (event?.type === "error") throw new Error(event.message);
        if (event) onEvent(event);
        boundary = frameEnd.exec(pending);
      }
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
