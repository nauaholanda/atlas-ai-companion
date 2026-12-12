"use client";

import { ArrowDown, ArrowUp, Globe, Wrench } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode, type SubmitEvent } from "react";
import AssistantReply from "./assistant-reply";
import { emptyPlan, streamChat, type ChatMessage, type Plan } from "./chat-stream";
import PlanUpdateActivity from "./plan-update-activity";
import StayPlan from "./stay-plan";

const greeting = "Hello! I am Atlas, I am here to help you plan the perfect stay, lets start with the destination, what do you have in mind?";
const greetingWords = greeting.split(" ");

type Tool = { kind: "tool"; id: string; name: string; finished: boolean };
type Reply = { kind: "reply"; text: string };
type Turn = { user: string; items: (Tool | Reply)[]; planChanges: Partial<Plan>; error?: string };

function hasMoreBelow(scrollArea: HTMLDivElement) {
  return scrollArea.scrollHeight - scrollArea.clientHeight - scrollArea.scrollTop > 2;
}

function Greeting({ complete }: { complete: boolean }) {
  const [wordCount, setWordCount] = useState(1);

  useEffect(() => {
    if (complete || wordCount >= greetingWords.length) return;
    const timer = window.setTimeout(() => setWordCount(wordCount + 1), 75);
    return () => window.clearTimeout(timer);
  }, [complete, wordCount]);

  return (
    <p className="workspace-message">
      <span className="sr-only">Atlas: {greeting}</span>
      <span aria-hidden="true" className="motion-reduce:hidden">
        {complete ? greeting : greetingWords.slice(0, wordCount).join(" ")}
      </span>
      <span aria-hidden="true" className="hidden motion-reduce:inline">{greeting}</span>
    </p>
  );
}

function Dots({ className }: { className: string }) {
  return (
    <span aria-hidden="true" className={className}>
      <span>.</span><span>.</span><span>.</span>
    </span>
  );
}

function ToolActivity({ tool, isActive }: { tool: Tool; isActive: boolean }) {
  const search = tool.name === "search";
  const Icon = search ? Globe : Wrench;
  const running = isActive && !tool.finished;
  let label: ReactNode;

  if (tool.finished) {
    label = search ? "Searched on web for informations." : `Finished ${tool.name}.`;
  } else if (running) {
    label = search ? <>Searching on <span className="workspace-highlight">web</span></> : `Running ${tool.name}`;
  } else {
    label = search ? "Web search interrupted." : `${tool.name} was interrupted.`;
  }

  return (
    <p className="workspace-message workspace-tool">
      <Icon aria-hidden="true" />
      <span>
        {label}
        {running && <Dots className="workspace-search-dots" />}
      </span>
    </p>
  );
}

export default function WorkspaceView() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [plan, setPlan] = useState(emptyPlan);
  const [draft, setDraft] = useState("");
  const [isBusy, setIsBusy] = useState(false);
  const [greetingVersion, setGreetingVersion] = useState(0);
  const [showJump, setShowJump] = useState(false);
  const viewport = useRef<HTMLDivElement>(null);
  const transcript = useRef<HTMLDivElement>(null);
  const composer = useRef<HTMLInputElement>(null);
  const activeRequest = useRef<AbortController | null>(null);
  const followLatest = useRef(true);
  const lastScrollTop = useRef(0);

  useEffect(() => {
    const scrollArea = viewport.current;
    const content = transcript.current;
    if (!scrollArea || !content) return;

    const observer = new ResizeObserver(() => {
      // A user scroll can move the viewport before its scroll event is delivered.
      if (scrollArea.scrollTop < lastScrollTop.current && hasMoreBelow(scrollArea)) {
        followLatest.current = false;
      }
      if (followLatest.current) {
        scrollArea.scrollTop = scrollArea.scrollHeight;
        lastScrollTop.current = scrollArea.scrollTop;
      }
      setShowJump(hasMoreBelow(scrollArea));
    });
    observer.observe(scrollArea);
    observer.observe(content);
    return () => observer.disconnect();
  }, []);

  useEffect(() => () => activeRequest.current?.abort(), []);

  function readScrollPosition() {
    const scrollArea = viewport.current;
    if (!scrollArea) return;
    const moreBelow = hasMoreBelow(scrollArea);
    // A queued event from auto-scrolling can arrive after more tokens add height.
    if (scrollArea.scrollTop !== lastScrollTop.current) {
      followLatest.current = !moreBelow;
      lastScrollTop.current = scrollArea.scrollTop;
    }
    setShowJump(!followLatest.current && moreBelow);
  }

  function jumpToLatest() {
    const scrollArea = viewport.current;
    if (!scrollArea) return;
    scrollArea.scrollTop = scrollArea.scrollHeight;
    lastScrollTop.current = scrollArea.scrollTop;
    followLatest.current = true;
    setShowJump(false);
  }

  function updateScrollAfterPlanToggle() {
    const scrollArea = viewport.current;
    if (!scrollArea) return;

    // The disclosure has already changed height. Keep the current offset and
    // follow future tokens only if the reader is still at the bottom.
    const moreBelow = hasMoreBelow(scrollArea);
    lastScrollTop.current = scrollArea.scrollTop;
    followLatest.current = !moreBelow;
    setShowJump(moreBelow);
  }

  function updateLastTurn(update: (turn: Turn) => Turn) {
    setTurns((current) => [...current.slice(0, -1), update(current[current.length - 1])]);
  }

  async function sendMessage(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const user = draft.trim();
    if (!user || activeRequest.current) return;

    const messages: ChatMessage[] = [{ role: "ai", content: greeting }];
    for (const turn of turns) {
      messages.push({ role: "user", content: turn.user });
      const reply = turn.items.find((item) => item.kind === "reply");
      if (reply?.text.trim()) messages.push({ role: "ai", content: reply.text });
    }
    messages.push({ role: "user", content: user });

    const request = new AbortController();
    activeRequest.current = request;
    setIsBusy(true);
    setDraft("");
    setTurns((current) => [...current, { user, items: [], planChanges: {} }]);
    jumpToLatest();
    composer.current?.focus({ preventScroll: true });

    try {
      await streamChat(messages, plan, request.signal, (event) => {
        switch (event.type) {
          case "on_plan_update":
            setPlan((current) => ({ ...current, [event.field]: event.entry }));
            updateLastTurn((turn) => ({
              ...turn,
              planChanges: { ...turn.planChanges, [event.field]: event.entry },
            }));
            break;
          case "on_tool_start":
            updateLastTurn((turn) => ({
              ...turn,
              items: [...turn.items, { kind: "tool", id: event.id, name: event.name, finished: false }],
            }));
            break;
          case "on_tool_end":
            updateLastTurn((turn) => ({
              ...turn,
              items: turn.items.map((item) =>
                item.kind === "tool" && item.id === event.id ? { ...item, finished: true } : item,
              ),
            }));
            break;
          case "on_chat_model_stream":
            updateLastTurn((turn) => ({
              ...turn,
              items: turn.items.some((item) => item.kind === "reply")
                ? turn.items.map((item) =>
                    item.kind === "reply" ? { ...item, text: item.text + event.chunk } : item,
                  )
                : [...turn.items, { kind: "reply", text: event.chunk }],
            }));
            break;
        }
      });
    } catch (error) {
      if (!request.signal.aborted) {
        updateLastTurn((turn) => ({
          ...turn,
          error: error instanceof Error ? error.message : "Atlas couldn’t reply. Please try again.",
        }));
      }
    } finally {
      activeRequest.current = null;
      if (!request.signal.aborted) setIsBusy(false);
    }
  }

  function reset() {
    if (activeRequest.current) return;
    setDraft("");
    setTurns([]);
    setPlan(emptyPlan);
    setGreetingVersion((current) => current + 1);
    jumpToLatest();
    viewport.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }

  return (
    <div className="workspace">
      <h1 id="atlas-chat-title" className="sr-only">Chat with Atlas</h1>
      <StayPlan plan={plan} isBusy={isBusy} onReset={reset} />
      <section className="workspace-chat" aria-labelledby="atlas-chat-title">
        <div className="workspace-transcript-frame">
          <div className="workspace-transcript" ref={viewport} tabIndex={0} aria-label="Chat messages" role="region" onScroll={readScrollPosition}>
            <div className="workspace-messages" ref={transcript} role="log" aria-busy={isBusy}>
              <Greeting key={greetingVersion} complete={turns.length > 0} />
              {turns.map((turn, index) => (
                <div className="workspace-turn" key={index}>
                  <p className="workspace-message workspace-user-message"><span className="sr-only">You: </span>{turn.user}</p>
                  {Object.keys(turn.planChanges).length > 0 && (
                    <PlanUpdateActivity
                      changes={turn.planChanges}
                      onToggle={updateScrollAfterPlanToggle}
                    />
                  )}
                  {turn.items.map((item) => item.kind === "tool" ? (
                    <ToolActivity key={`tool-${item.id}`} tool={item} isActive={isBusy && index === turns.length - 1} />
                  ) : (
                    <AssistantReply key="reply" text={item.text} />
                  ))}
                  {turn.error && <p className="workspace-message workspace-muted" role="alert">{turn.error}</p>}
                </div>
              ))}
            </div>
          </div>
          {showJump && (
            <button className="workspace-button workspace-jump" type="button" aria-label="Jump to latest message" onClick={() => {
              jumpToLatest();
              viewport.current?.focus({ preventScroll: true });
            }}>
              <ArrowDown aria-hidden="true" />
            </button>
          )}
        </div>
        <div className="workspace-busy" role="status">
          {isBusy && <><span className="sr-only">Atlas is preparing a reply.</span><Dots className="workspace-thinking-dots" /></>}
        </div>
        <form className="workspace-composer" onSubmit={sendMessage}>
          <label className="sr-only" htmlFor="workspace-message">Send a message to Atlas</label>
          <input id="workspace-message" ref={composer} placeholder="Send a message to Atlas" value={draft} onChange={(event) => setDraft(event.target.value)} autoComplete="off" />
          <button className="workspace-button workspace-send" type="submit" aria-label="Send message" disabled={isBusy || !draft.trim()}>
            <ArrowUp aria-hidden="true" />
          </button>
        </form>
      </section>
    </div>
  );
}
