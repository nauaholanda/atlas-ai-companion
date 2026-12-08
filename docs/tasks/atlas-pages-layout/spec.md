# Atlas pages layout

## Overview

Give every Atlas page a shared header and consistent spacing around its content.

## Requirements

- Inset the header and page content by 16px on all four sides of the viewport.
- Show `ATLAS.` at the upper left in bold, 24px type using the main text color.
- Show an optional uppercase page subtitle immediately after the wordmark. `WORKSPACE` and `NEW STAY` are examples of page subtitles.
- Show `EXPLORE - PLAN - LIVE` as text on the right. Use the same smaller type and muted text color for the tagline and the subtitle.
- Render the page content below the header with 8px of top padding.
- Apply the layout to the home page without a subtitle. Replace the placeholder heading with `Welcome to Atlas` and center it horizontally and vertically in the content area below the header.

## Acceptance criteria

- The home page shows one Atlas wordmark and the exact tagline. Future pages can supply a subtitle without duplicating the layout.
- The home page shows `Welcome to Atlas` centered in its content area at narrow and wide viewport sizes.
- At narrow and wide viewport sizes, the header and content have a 16px outer inset, and the content starts 8px below the header.
- The tagline stays right-aligned and can move to a second row when the header has too little room. The wordmark and subtitle stay grouped, and the layout avoids horizontal scrolling.
- The wordmark uses the existing foreground color. Both supporting labels use the same type size and meet the design guide’s contrast target.
