# Workspace page specification

## Overview

Replace the `/workspace` placeholder with a travel-planning conversation and a live summary of the stay. Use the supplied draft as the page reference and follow the Atlas design system for the shared shell and controls.

## Layout

- On desktop, give the plan the left quarter and chat the right three quarters. Distinguish the plan with its own tinted panel.
- On narrow screens, stack the plan above chat and keep the composer visible while the transcript scrolls. Keep the plan and reset action reachable without horizontal scrolling.
- Allow Atlas messages to use the full chat width. Limit user messages to two thirds of the chat area on desktop and allow wider user bubbles on narrow screens.

## Chat

- On entry and after reset, reveal this greeting word by word: “Hello! I am Atlas, I am here to help you plan the perfect stay, lets start with the destination, what do you have in mind?”
- Keep the warm ivory composer below the transcript. Use “Send a message to Atlas” as the placeholder and a right-aligned, accessible up-arrow button to send. Prevent blank submissions and disable sending while Atlas is processing a turn.
- Animate each new user message into a right-aligned primary-color card. Render assistant text left-aligned on the page background and append each streamed token in order, preserving whitespace.
- Leave 36px between messages from the user and Atlas at the default font size.
- Show three sequentially bouncing dots above the composer while Atlas processes a turn, including during search and reply streaming.
- Show “Searching on web...” for each active search, highlighting “web” and revealing the trailing dots in sequence. On completion, show “Searched on web for informations.” Track each call independently and show a small globe before the muted status text.
- When Atlas streams a plan update, show a collapsed “Stay plan updated” row with regular-weight text, an edit icon, and an up arrow immediately after the user’s message, ahead of tool activity and the reply. Opening it shows only the fields updated in that turn, using the icons and status labels from **Your stay**. Show each updated value when present. Expanding the row pushes later chat content down while preserving the reader’s scroll position.
- Follow new content while the reader is at the bottom. When the reader scrolls up and more content is below, preserve their position and provide an accessible down-arrow button to jump to the latest content.
- Honor reduced-motion preferences and keep controls keyboard accessible.

## Stay plan

- Show “Your stay” on a softly rounded, tinted panel. Begin with all five fields unset.
- Show the number of decisions made out of five and a progress bar based on the number of `DECIDED` fields.
- Give Destination, Period, Budget, Experiences, and Transport their own rows with an icon and a status. Display `DECIDED`, `EXPLORING`, and `TBD` as “Decided”, “Exploring”, and “Not decided”. Show the value beneath the status when a decided or exploring field has a value.
- Place an icon button labeled “Reset planning” opposite “Your stay” in the plan header. Disable it only during a user turn. Activating it clears the draft, transcript, and plan and replays the greeting.

## API behavior and scope

- Send the chronological conversation and current plan snapshot on each turn as described in the [workspace chat contract](../../contracts/workspace_chat.md). Apply plan updates as they arrive and include the latest snapshot in the next turn.
- Process complete [SSE frames](../../contracts/events_streaming.md), including when network reads split a frame. Keep the conversation and received plan updates visible if a turn fails or is interrupted, show a readable error, and restore the controls.
- Keep the workspace state in the open page. This task covers the frontend experience and the existing chat integration.

## Acceptance criteria

- At wide and narrow viewport sizes, chat and plan follow the specified layout, the composer stays visible during transcript scrolling, and the jump button returns to the latest message.
- The greeting, user message animation, busy dots, search states, and token-by-token reply follow the specified behavior and copy.
- Streamed plan changes update each row’s status and value and the decision progress, and the next turn sends the revised snapshot and chronological history.
- Successful, failed, and interrupted turns restore sending and reset. Reset returns the workspace to the initial chat and plan.
