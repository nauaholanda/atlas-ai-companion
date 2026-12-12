# Planning workspace

Open `/workspace` through **Plan your next stay** on the home page. Atlas greets the traveler and asks where they want to stay. The workspace keeps one conversation and plan in memory for the current page visit.

The desktop workspace gives the stay plan the left quarter and chat the right three quarters, with 32px of outer padding at the default font size. On narrow screens, the workspace uses 24px of padding, the plan sits above chat, and the composer stays pinned to the viewport while the traveler reads either section. Messages scroll within the chat panel. A down arrow returns the reader to the latest message after they scroll up.

Atlas shows when it is working, displays web search progress, and formats its answer as Markdown as text arrives. The **Your stay** panel shows decision progress out of five and gives each field its own status and current value. When Atlas updates the plan, **Stay plan updated** appears after the user’s message and ahead of tool activity and the reply. Expand it to see the fields changed in that turn. The [plan status rules](./status-rules.md) describe when a field changes status.

Sending and **Reset planning** are disabled during an active turn. If Atlas cannot finish, the workspace keeps the chat and plan updates received so far and re-enables both actions. The reset icon in the **Your stay** header clears the chat, draft, and plan and replays the greeting.

The frontend forwards the current conversation and plan to the [workspace chat endpoint](../../../contracts/workspace_chat.md) and consumes the [streaming events](../../../contracts/events_streaming.md).
