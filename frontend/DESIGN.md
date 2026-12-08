# Atlas — Design System

## 1. Visual Identity

Atlas follows a minimalist, warm, and organic visual language inspired by nature, slow living, and intentional travel.

The interface should feel calm, approachable, and purposeful rather than corporate or overly technological. Visual design should support exploration and decision-making without competing for the user's attention.

Core principles:

- Simplicity over decoration.
- Warm, earthy colors over cold or highly saturated palettes.
- Generous negative space and clear visual hierarchy.
- Consistency over unnecessary visual variation.
- Functionality over visual complexity.
- A conversational and human-centered experience.

## 2. Color Palette

The palette is composed of warm neutrals, muted greens, and a restrained terracotta accent. Colors must have consistent semantic roles throughout the application.

| Token | Color | Hex | Purpose |
| --- | --- | --- | --- |
| `background` | Sand | `#E5E0D3` | Main application background |
| `primary` | Forest green | `#394B3B` | Primary actions, active elements, and strong emphasis |
| `secondary` | Muted olive | `#7D876D` | Secondary actions and supporting visual elements |
| `accent` | Terracotta | `#B78059` | Selective emphasis and highlighted words |
| `foreground` | Charcoal | `#30382F` | Main text, headings, and icons |
| `surface` | Warm ivory | `#EFECE5` | Input fields and subtly differentiated surfaces |

### Color usage

- Sand is the default background across the application.
- Forest green is the main interactive color.
- Olive supports the primary color without competing with it.
- Terracotta should be used sparingly to emphasize meaningful words or details.
- Text should use charcoal or another sufficiently contrasting neutral. Supporting text may use a softer neutral.
- Light text on dark surfaces should use a warm off-white rather than pure white.
- Avoid pure white as the dominant background, saturated colors, gradients, and unnecessary color variations.
- Color must not be the sole indicator of meaning, status, or interactivity.

The palette is based on the initial visual draft. The accent value is approximate; additional semantic colors and accessible variants should be defined when needed.

## 3. Typography

Use a single, clean sans-serif typeface across the application. It should feel modern, friendly, and understated, with good readability at both small and large sizes.

**Proposed font family:** Inter, with a system sans-serif fallback. The exact typeface used in the original draft has not been established.

### Typographic hierarchy

| Role | Suggested size | Weight | Purpose |
| --- | --- | --- | --- |
| Brand wordmark | 24px | 700 | Persistent brand identity |
| Display heading | 32px | 600 | Highest-level emphasis |
| Main title | 24px | 500–600 | Primary content heading |
| Section heading | 18px | 500–600 | Content organization |
| Subtitle | 14–16px | 400 | Supporting context and guidance |
| Body text | 14–16px | 400 | General content |
| Button text | 14px | 500–600 | Interactive action labels |
| Label / metadata | 12–14px | 400–500 | Supporting information and field labels |

These values are initial implementation recommendations, not fixed measurements from the mockup. Typography should scale appropriately with the viewport and user preferences.

### Titles and subtitles

- Titles should be concise, conversational, and written in sentence case.
- Use medium or semibold weights rather than excessively heavy headings.
- Selected words or phrases may use the accent color to reinforce meaning, provided they maintain sufficient contrast.
- Subtitles should be visually subordinate through smaller size, regular weight, and a muted foreground color.
- Keep titles and their supporting subtitles visually grouped, with more space separating the group from unrelated content.
- Center headings for focused, single-purpose content and left-align them for information-dense content.
- Avoid unnecessary uppercase text, excessive bolding, and decorative typefaces.

## 4. Layout

### Application shell

- Inset the shared header and content by 16px on all sides. Start the main content area below the header with 8px of top padding.
- Place the bold 24px `ATLAS.` wordmark at the upper left in the main text color. Place an optional uppercase page subtitle immediately beside it.
- Place `EXPLORE - PLAN - LIVE` at the upper right. Use the same muted text color and 14px size for the tagline and subtitle. When the header is too narrow, allow the tagline to move onto a second row while keeping it right-aligned.
- Use the application background behind the header.

### Content composition

- Use centered, constrained content for focused interactions.
- Use wider, structured layouts when content requires more working space.
- Maintain consistent horizontal padding and clear alignment between related elements.
- Group related content through proximity and spacing before introducing borders or additional surfaces.
- Use subtle dividers when adjacent content areas need separation.
- Avoid wrapping every section in a card. Prefer open layouts on the shared background.
- Preserve intentional negative space without sacrificing usability or readability.

### Responsive behavior

Layouts must adapt to available screen space. Multi-column arrangements may collapse or stack on smaller screens. Maintain logical reading order, comfortable padding, and access to primary actions without horizontal overflow.

## 5. Spacing

Use a consistent spacing scale instead of arbitrary margins and padding. A proposed 4px-based scale is:

`4px`, `8px`, `12px`, `16px`, `24px`, `32px`, `48px`, `64px`.

Use smaller spacing within related content groups and larger spacing between independent sections. Related components should share common alignment, and interactive elements should have enough internal padding to remain comfortable to use.

## 6. Buttons and Interactive Elements

Buttons use a compact rectangular shape with softly rounded corners, solid fills, concise labels, and no prominent shadows.

| Variant | Appearance | Usage |
| --- | --- | --- |
| Primary | Forest green background with light text | Main or preferred action |
| Secondary | Muted olive background with contrasting text | Supporting or alternative action |
| Tertiary | Transparent background with contrasting text | Low-emphasis actions, when needed |

- Establish one visually dominant action per interaction group.
- Keep related buttons consistent in height, padding, and corner radius.
- Use action-oriented labels in sentence case.
- Avoid gradients, pill-shaped buttons as the default, and excessive icon decoration.
- Icon-only actions must have accessible names and clear interaction affordances.
- Define distinct hover, focus, active, disabled, and loading states without changing the overall visual language.
- Choose foreground colors based on contrast requirements rather than assuming light text works on every colored background.

## 7. Inputs and Form Controls

- Use warm ivory surfaces to differentiate input fields from the main background.
- Maintain softly rounded corners, subtle boundaries, and a flat appearance.
- Place concise labels near their corresponding controls, with supporting text only when necessary.
- Use muted, readable placeholder text for examples or hints; placeholders must not replace labels.
- Keep control heights, padding, and typography consistent.
- Focus and validation states must be clearly identifiable.
- Avoid heavy borders unless necessary for accessibility.

## 8. Icons and Visual Elements

- Prefer simple outline icons with consistent stroke weight and proportions.
- Use neutral or primary colors for icons by default.
- Icons should communicate meaning or support an action rather than serve as unnecessary decoration.
- Pair unfamiliar icons with descriptive labels.
- Use subtle lines, indicators, and surface differences to communicate structure or progression.

## 9. Borders, Corners, and Elevation

Atlas favors a flat visual appearance.

- Use small, consistent corner radii for buttons, inputs, and compact surfaces; 6–8px is a proposed starting point.
- Larger containers may use slightly softer corners when a distinct container is necessary.
- Use thin, low-emphasis dividers for structural separation.
- Avoid heavy outlines, prominent shadows, glass effects, and excessive elevation.
- Introduce elevation only when it helps distinguish an overlay or interactive layer.
- Do not treat the rounded outer frames of the design mockups as a requirement for the application viewport itself.

## 10. Content and Tone

The interface should communicate as a helpful companion rather than an administrative tool.

- Use friendly, natural, and concise language.
- Prefer direct questions and actionable guidance over technical terminology.
- Make supporting information useful rather than decorative.
- Maintain consistent capitalization and terminology.
- Avoid excessive enthusiasm, unnecessary explanations, and artificial marketing language.
- Keep feedback and status messages visually clear without making them unnecessarily prominent.

## 11. Accessibility

Visual consistency must not come at the expense of usability.

- Target WCAG AA contrast: at least 4.5:1 for normal text and 3:1 for large text and relevant non-text interface elements.
- Introduce darker accent or secondary variants where the base palette does not meet contrast requirements.
- Provide visible keyboard focus and logical keyboard navigation.
- Ensure controls have accessible labels and sufficiently large interaction targets.
- Do not rely exclusively on color to convey state or meaning.
- Support text resizing and respect reduced-motion preferences if animations are introduced.

## 12. Implementation Guidelines

- Centralize colors, typography, spacing, and corner radii as design tokens.
- Build shared components for recurring interface patterns.
- Use the root layout’s `@subtitle` slot for route subtitles. For a route without a subtitle, return an empty matching slot page to clear a previous subtitle during client navigation.
- Reuse existing tokens and components before introducing new ones.
- Avoid hardcoded visual values and unnecessary one-off component variants.
- Keep page-specific layout and behavior in the corresponding page specifications, not in this document.
- When a new design decision is required, follow the existing visual principles and seek approval before introducing a new foundational token or pattern.
- Update this document whenever an approved change affects the application-wide design system.

This document defines shared visual principles, not individual page specifications. Proposed typography, spacing, responsive behavior, and interaction states extend the initial visual draft and should be validated during implementation.
