# Layout 20: icon-row-4

## Trigger keywords
4つのポイント / 4アイコン / 4要素並列 / 4キーワード

## Position rule
Anywhere when exactly 4 items need bold visual presentation

## Visual structure
- Title at top
- 4 large icons in a horizontal row at center
- Each icon with title + 1-line description below
- More icon-focused than card-focused (icons are the star)

## Required content
- title: "メインタイトル"
- items: [{icon, title, description}] (exactly 4)

## Prompt template
```
LAYOUT: 4-ICON HORIZONTAL ROW (icons are dominant, NOT cards).

STRUCTURE:
- Top 25%: large title "{{title}}" (bold, center or left aligned)
- Middle 60%: EXACTLY 4 LARGE ICONS in a horizontal row
  - Each icon takes ~22% of width
  - Icons are LARGE (120pt+) and visually dominant
  - Below each icon: short title (24pt bold) + 1-line description (16pt)
  - Equal spacing between icons
  - NO card backgrounds, NO frames around icons (just icons floating)
  - Icons can be flat-style with brand accent color
- Bottom 15%: optional caption or accent text

ITEMS:
{{#each items}}
- {{icon}} {{title}}: {{description}}
{{/each}}

CRITICAL:
- 4 ICONS must be visually dominant (not text-heavy cards)
- Horizontal row arrangement is mandatory
- Do NOT wrap icons in cards/boxes - they should feel "open"
- This is DIFFERENT from cards-2x2: less framing, more icon-focused
```
