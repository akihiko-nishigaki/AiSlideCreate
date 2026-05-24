# Layout 02: agenda-toc

## Trigger keywords
目次 / アジェンダ / 全体像 / 概要 / agenda / toc / index

## Position rule
**Slide 2 if deck >= 4 slides**

## Visual structure
- Section header "目次" or "AGENDA"
- 3-6 numbered items
- Each item: title + brief description
- Left-aligned, clean

## Required content
- heading: "目次" or "AGENDA"
- items: [{number, title, description}]

## Prompt template
```
Create a 16:9 AGENDA/TOC slide.
Replicate reference image's STYLE.

LAYOUT:
- Top CENTER (horizontally centered): heading "{{heading}}"
- Vertical list of {{items.length}} items, CENTERED as a block on the canvas:
  {{#each items}}
  {{number}} {{title}} — {{description}}
  {{/each}}
- The entire list block is HORIZONTALLY CENTERED (equal left/right margins).
- Numbers align on a vertical line, text starts at uniform indent to their right.
- Generous line spacing.
- Numbers prominent (circles or pills).
```
