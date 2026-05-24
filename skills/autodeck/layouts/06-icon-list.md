# Layout 06: icon-list

## Trigger keywords
リスト / 一覧 / ポイント / 項目 / list / 特徴

## Position rule
Anywhere when items are 5+ and don't fit cards

## Visual structure
- Title at top
- Vertical list, each row: icon + text
- 5-7 items typical

## Required content
- title: "メインタイトル"
- items: [{icon, text}] (5-7 items)

## Prompt template
```
Create a 16:9 slide with ICON-PREFIXED LIST.
Replicate reference image's STYLE.

LAYOUT:
- Top CENTER (horizontally centered): title "{{title}}"
- Vertical list ({{items.length}} items), CENTERED as a block on the canvas:
  {{#each items}}
  - {{icon}} {{text}}
  {{/each}}
- The entire list block is HORIZONTALLY CENTERED (equal left/right margins).
- Within each row, icon+text starts from a uniform left edge (consistent indent),
  but the list block itself is centered on the canvas.
- Each row equally spaced vertically.
- Icons consistent style and color.
```
