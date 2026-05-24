# Layout 04: cards-3col

## Trigger keywords
3つの / 三つ / 三大 / 3カラム / 3つのポイント / 機能比較 / プラン

## Position rule
Anywhere in middle content

## Visual structure
- Title at top
- 3 equal cards side-by-side
- Each card: icon + title + description

## Required content
- title: "メインタイトル"
- cards: [{icon, title, description}] (exactly 3)

## Prompt template
```
Create a 16:9 slide with 3-COLUMN CARD GRID.
Replicate reference image's STYLE.

LAYOUT:
- Top: title "{{title}}"
- Middle: 3 equal cards in a row
  {{#each cards}}
  - Card with icon "{{icon}}" + title "{{title}}" + description "{{description}}"
  {{/each}}
- Cards have consistent shadow and corner radius
- Equal spacing, all same height
```
