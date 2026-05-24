# Layout 28: qa-answer

## Trigger keywords
共通点 / 答え / 回答 / ANSWER / Q&A / FAQ / 解決策 / 結論は / 答えは

## Position rule
For revealing an answer to a previously stated question

## Visual structure
- ANSWER badge top-left (pill-shaped, accent color)
- Section title centered or top-right
- Large quoted answer box in center (with " ... " quote marks)
- 3 small supporting badges/chips below

## Required content
- title: "質問のテーマ"
- answer: "回答(短く太く)"
- supports: ["補足1", "補足2", "補足3"] (3 items)

## Prompt template
```
LAYOUT: Q&A ANSWER reveal slide.

STRUCTURE:
- Top-left: "ANSWER" badge (pill-shaped, bold, accent color background)
- Top (centered or top-right): title "{{title}}" (medium-large)
- Center 60%: large QUOTE BOX (rounded rect with thick border)
  - Inside: "{{answer}}" surrounded by large opening " and closing " quote marks
  - Quote marks: huge, semi-transparent accent color
  - Answer text: bold, 60-80pt, centered within box
- Bottom: 3 small support BADGES side-by-side, horizontally CENTERED
  {{#each supports}}
  - badge {{this}} (icon + short text, pill-shaped)
  {{/each}}
- Generous whitespace

CRITICAL — READ THIS BEFORE DRAWING:
- ANSWER badge is the "tag" indicating this is the resolution of a question
- The quote box is the focal point with the actual answer "{{answer}}"
- 3 support badges reinforce the answer with concise highlights
- Each support badge is HORIZONTALLY distributed (not stacked vertically)
- The entire composition CENTERED on canvas (symmetric margins)

✗ ABSOLUTELY FORBIDDEN on this slide:
  ✗ Numbered lists (1, 2, 3, 4 / ①②③④)
  ✗ Vertical bullet lists or step-numbered rows
  ✗ Multiple sub-items stacked vertically inside the quote box
  ✗ Even if items / steps / 4+ bullets appear in the input,
    DO NOT render them as a vertical list.
    Use them ONLY as the SINGLE answer text and 3 horizontal support badges.

Structure target:
  [ANSWER badge]
  [title]
  ╭──────────────────────────╮
  │  " {{answer}} "          │  ← ONE big quote, NOT a list
  ╰──────────────────────────╯
  ( badge1 )  ( badge2 )  ( badge3 )   ← horizontal row
```
