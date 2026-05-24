# Layout 21: badge-grid

## Trigger keywords
NG項目 / タグ / 属性 / キーワード / 多数項目 / バッジ

## Position rule
Anywhere when 5-8 items need compact display

## Visual structure
- Title at top
- Pill-shaped badges arranged in grid (2-3 rows)
- Each badge is a compact pill/chip
- Tag-like, scannable

## Required content
- title: "メインタイトル"
- items: [string] (5-8 items)
- subtitle: optional context

## Prompt template
```
LAYOUT: PILL/BADGE GRID (compact tag-like display, NOT a list).

STRUCTURE:
- Top 20%: title "{{title}}" (bold)
- Optional subtitle below title (smaller, lighter)
- Middle 70%: {{items.length}} PILL-SHAPED BADGES arranged in grid
  - Each badge: rounded pill shape (border-radius: 50px)
  - Padding: 12px 24px
  - Background: light accent color (semi-transparent)
  - Border: 2px solid accent color
  - Center-aligned text in badge
  - Each badge contains an icon + text
  - Wrap into 2-3 rows
  - Center-align all rows
  - Gap between badges: 12px

ITEMS:
{{#each items}}
- {{this}}
{{/each}}

CRITICAL:
- This is a PILL/BADGE/CHIP grid, NOT a list (no bullets, no numbers).
- Badges are compact (smaller than cards).
- Visual feel: like tag cloud or filter chips.
- Distinctly different from step-numbered or icon-list (which are vertical).
```
