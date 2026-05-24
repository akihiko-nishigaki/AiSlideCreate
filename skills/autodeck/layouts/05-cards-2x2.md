# Layout 05: cards-2x2

## Trigger keywords
4つの / 4要素 / 2x2 / 4象限 / quadrant

## Position rule
Anywhere in middle content (when exactly 4 items)

## Visual structure
- Title at top
- 4 cards in 2x2 grid
- Each card: icon + title + short description

## Required content
- title: "メインタイトル"
- cards: [{icon, title, description}] (exactly 4)

## Prompt template
```
Create a 16:9 slide with 2x2 CARD GRID (4 cards).
Replicate reference image's STYLE.

LAYOUT:
- Top: title "{{title}}"
- Middle: 2x2 grid of equal cards
  {{#each cards}}
  - Card with icon "{{icon}}", title "{{title}}", description "{{description}}"
  {{/each}}
- Cards equal size, consistent styling
```
