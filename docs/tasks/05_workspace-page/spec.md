# Workspace page specification

## Overview

Replace the `/workspace` placeholder with a travel-planning conversation and a live summary of the stay. Use the supplied draft as the page reference and follow the Atlas design system for the shared shell and controls.

## Layout

- On desktop, give chat the left three quarters and the plan the right quarter, separated by a subtle divider.
- On narrow screens, stack the plan below chat and keep the composer visible while the transcript scrolls. Keep the plan and reset action reachable without horizontal scrolling.
- Allow Atlas messages to use the full chat width. Limit user messages to two thirds of the chat area on desktop and allow wider user bubbles on narrow screens.

## Chat

- On entry and after reset, reveal this greeting word by word: “Hello! I am Atlas, I am here to help you plan the perfect stay, lets start with the destination, what do you have in mind?”
- Keep the warm ivory composer below the transcript. Use “Send a message to Atlas” as the placeholder and a right-aligned, accessible up-arrow button to send. Prevent blank submissions and disable sending while Atlas is processing a turn.
- Animate each new user message into a right-aligned primary-color card. Render assistant text left-aligned on the page background and append each streamed token in order, preserving whitespace.
- Leave 36px between messages from the user and Atlas at the default font size.
- Show three sequentially bouncing dots above the composer while Atlas processes a turn, including during search and reply streaming.
- Show “Searching on web...” for each active search, highlighting “web” and revealing the trailing dots in sequence. On completion, show “Searched on web for informations.” in the secondary text color. Track each call independently and show a globe before its status text.
- Follow new content while the reader is at the bottom. When the reader scrolls up and more content is below, preserve their position and provide an accessible down-arrow button to jump to the latest content.
- Honor reduced-motion preferences and keep controls keyboard accessible.

## Stay plan

- Show “Your stay plan” at regular weight with “plan” highlighted. Begin with all five fields unset.
- Show all three groups with their counts out of five. Use the highlight color for “Decided”, the primary text color for “Exploring”, and the secondary text color for “To be decided”. Group fields by `DECIDED`, `EXPLORING`, and `TBD` respectively.
- Display the fields as Destination, Experiences, Period, Transport, and Budget. For decided and exploring fields, show each name in primary text and its value in secondary text. For unset fields, show only the names in primary text, with commas between items and “and” before the last item.
- Place “Plan another stay” at the bottom of the plan panel, using the secondary action color and contrasting light text. Disable it only during a user turn. Activating it clears the draft, transcript, and plan and replays the greeting.

## API behavior and scope

- Send the chronological conversation and current plan snapshot on each turn as described in the [workspace chat contract](../../contracts/workspace_chat.md). Apply plan updates as they arrive and include the latest snapshot in the next turn.
- Process complete [SSE frames](../../contracts/events_streaming.md), including when network reads split a frame. Keep the conversation and received plan updates visible if a turn fails or is interrupted, show a readable error, and restore the controls.
- Keep the workspace state in the open page. This task covers the frontend experience and the existing chat integration.

## Acceptance criteria

- At wide and narrow viewport sizes, chat and plan follow the specified layout, the composer stays visible during transcript scrolling, and the jump button returns to the latest message.
- The greeting, user message animation, busy dots, search states, and token-by-token reply follow the specified behavior and copy.
- Streamed plan changes update values and counts for all three groups, and the next turn sends the revised snapshot and chronological history.
- Successful, failed, and interrupted turns restore sending and reset. Reset returns the workspace to the initial chat and plan.
