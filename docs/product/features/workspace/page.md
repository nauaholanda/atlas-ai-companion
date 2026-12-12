# Planning workspace

Open `/workspace` through **Plan your next stay** on the home page. Atlas greets the traveler and asks where they want to stay. The workspace keeps one conversation and plan in memory for the current page visit.

The desktop workspace gives chat three quarters of the width and the stay plan one quarter, with 32px of outer padding at the default font size. On narrow screens, the workspace uses 24px of padding, the plan sits below chat, and the composer stays pinned to the viewport while the traveler reads either section. Messages scroll within the chat panel. A down arrow returns the reader to the latest message after they scroll up.

Atlas shows when it is working, displays web search progress, and formats its answer as Markdown as text arrives. Plan fields move among **Decided**, **Exploring**, and **To be decided** as updates arrive. Each group counts its fields out of five. The [plan status rules](./status-rules.md) describe when a field changes groups.

Sending and **Plan another stay** are disabled during an active turn. If Atlas cannot finish, the workspace keeps the chat and plan updates received so far and re-enables both actions. **Plan another stay** clears the chat, draft, and plan and replays the greeting.

The frontend forwards the current conversation and plan to the [workspace chat endpoint](../../../contracts/workspace_chat.md) and consumes the [streaming events](../../../contracts/events_streaming.md).
