# Layout 19: step-horizontal

## Trigger keywords
横並びステップ / ランキング / 4ステップ / 5位 / 横並び番号

## Position rule
Anywhere when 3-5 items need horizontal display

## Visual structure
- Title at top (large, dominant)
- 3-5 horizontal vertical-cards across the middle
- Each card: number badge (top) + title + description
- Connected by arrows or sequential

## Required content
- title: "メインタイトル"
- steps: [{number, title, description}] (3-5 items)

## Prompt template
```
LAYOUT: HORIZONTAL STEP CARDS (must be horizontal, NOT vertical list).

STRUCTURE:
- Top 20%: title "{{title}}" (large, bold, left or center aligned)
- Middle 70%: {{steps.length}} cards arranged HORIZONTALLY in a single row
  - Each card width: equal (1/N of available width)
  - Each card structure (top-to-bottom):
    * Large number badge at top (01, 02, 03... in circle/square, ~80pt)
    * Bold step title below number
    * Short description at bottom
  - Cards separated by small gap or arrow icon →
  - All cards SAME height and width
- Bottom 10%: optional conclusion text

STEPS DATA:
{{#each steps}}
- Step {{number}}: {{title}} — {{description}}
{{/each}}

CRITICAL:
- This MUST be a HORIZONTAL row of cards (NOT a vertical list).
- Each card is a column with number-title-description stacked.
- Do NOT use a vertical 1-2-3-4 list layout.
- The horizontal arrangement is mandatory.
```
