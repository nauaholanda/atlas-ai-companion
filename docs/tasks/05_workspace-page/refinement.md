Assistant Markdown: changed replies from raw Markdown in the transcript to styled Markdown during streaming and added formatting guidance to the assistant prompt.
Follow-up question: changed the assistant prompt from asking for clarification when needed to ending every reply with a question about the current topic or next open plan field, after any sources.
Desktop scrolling: changed long streamed replies from potentially scrolling the whole page to scrolling within the transcript with the composer and header visible.
Workspace outer padding: increased from 16px on all screens to 32px on desktop and 24px on mobile, with the composer aligned to the new inset.
Streaming scroll: changed automatic following so delayed scroll events no longer stop the transcript from following new tokens, while scrolling up still preserves the reader’s position.
Chat scrollbar: replaced the browser-default appearance with a thinner theme-colored thumb and transparent track.
Destination label: replaced “place” with “destination” in the chat greeting and stay plan.
Message spacing and width: increased the spacing between user and Atlas messages from 12px to 36px and allowed Atlas replies to use the full chat width.
Tool status icons: added a globe before web search statuses and a wrench before other tool statuses.
Tool status styling: reduced the type and icon size, tightened the gap, and switched tool status text to a muted color.
Stay plan panel: replaced grouped status counts with a tinted Your stay panel, a decision progress bar, and individual fields with icons, statuses, and values.
Reset planning: moved the text action from the bottom of the stay panel to an icon button labeled Reset planning beside the title.
Workspace order: moved the stay plan from the right to the left on desktop and from below to above the chat on mobile.
Streamed plan changes: added a collapsible activity row before tools and assistant replies, with changed field icons, values, and statuses. Opening the row keeps the reader’s scroll position.
