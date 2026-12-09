# Landing page specification

## Overview

Replace the welcome screen at `/` with a concise introduction to Atlas and a direct path to the planning workspace.

## Requirements

- Keep the shared Atlas header and sand background. Center the landing content in the available space below the header, with generous surrounding space.
- Show “A different place. A different pace.” as a large, regular-weight heading. Highlight “A different pace.” in terracotta with enough contrast against the background.
- Show “Discover places that feel like somewhere you belong.” and “Get ready to experience them.” as smaller supporting text. Start each sentence on its own line and allow it to wrap on narrow screens.
- Show a single primary action labeled “Plan your next stay” with the system primary background. Activating it navigates to `/workspace`.
- Provide a minimal screen at `/workspace` with a single centered message, “The workspace is coming soon.” Use the shared Atlas shell.

## Acceptance criteria

- `/` displays the specified heading, supporting text, and CTA, with the accent applied to the second sentence of the heading.
- The content stays centered and readable at narrow and wide viewport sizes, with no horizontal overflow and a visible keyboard focus indicator on the CTA.
- Activating the CTA with a pointer or keyboard reaches `/workspace` and shows the centered message. Direct visits show the same message.
