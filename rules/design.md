---
paths:
  - "**/*.{css,svg,mmd,tsx,jsx,astro}"
---

# Design Defaults

> Loads when Claude works on a style, diagram, or page file, and `/map-out` reads it when drawing. To load it from the start, add `@~/.claude/rules/design.md` to a repo's `CLAUDE.md`. Not in the Codex/OpenCode exports.

The house look for anything visual: docs sites, diagrams, internal tools, slides. A repo with its own brand or design system wins over this file.

## Palette: dark blue

| Token | Hex | Use |
|---|---|---|
| background | `#0b1220` | the page |
| panel | `#16264a` | boxes, cards, library code in a diagram |
| line | `#8fb0e8` | borders, arrows, secondary text |
| accent | `#60a5fa` | links, outlines, highlights |
| text | `#dbe7ff` | body text and labels |
| primary | `#2563eb` (white text, `#93c5fd` outline) | the thing to look at first: what you run, the live state |
| pale | `#bfdbfe` (`#0b1220` text) | stores, outputs, end states |

Dark by default. Blues only: no second hue unless it carries meaning (an error, a warning), and say what each colour means next to the figure.

## Type

- Text: IBM Plex Sans. Code: IBM Plex Mono. Diagrams use the text font.
- No default fonts (system sans, Helvetica, Trebuchet) left showing in a figure.

## Diagrams and figures

- No line or arrow crosses text or a node. Reorder, merge, or split until none does.
- No box or chip behind a label on a line; the label masks the line with the page colour.
- Every arrow is labelled, at full text brightness. No faded or half-opacity text.
- No decoration that carries no information: step numbers, drop shadows, gradients.
- Sizing: a figure fills the content width, and its text is no smaller than the body text beside it.

## Docs

- Docs sites are Zensical over the repo's `docs/` Markdown, diagrams in Mermaid (ZenUML for sequence). The site files in `skills/map-out/site/` carry this look.
- Title a page for what it is (`<repo> architecture`), not for the tool that wrote it.
