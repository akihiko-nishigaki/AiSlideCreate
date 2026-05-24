# Layout 27: hero-statement

## Trigger keywords
結論 / 核心 / 主張 / 大事 / これが / 答え / hero / statement / 大切なのは

## Position rule
For delivering the single most important message of a section

## Visual structure
- Optional small label/tag at top
- HUGE bold single-line (or 2-line) statement, horizontally centered
- Underline or strong visual emphasis on key keyword
- Optional small subtext below
- Heavy whitespace, no clutter

## Required content
- title: "核心メッセージ (短く強く)"
- subtitle: "(optional) 補足"
- highlight_keyword: "(optional) 強調する単語"

## Prompt template
```
LAYOUT: HERO STATEMENT slide (single big message, centered).

STRUCTURE:
- Top (optional): small tag/label "{{label}}" if provided (pill-shaped, accent color)
- Center (60% of canvas height): HUGE bold statement "{{title}}"
  - Font size: 90-130pt depending on length
  - Horizontally CENTERED on the canvas
  - 1-2 lines max
  - If "{{highlight_keyword}}" is specified, underline that word with thick accent line
- Below statement: smaller subtext "{{subtitle}}" (40% smaller, gray or muted)
- Plenty of whitespace top and bottom
- Decorative motifs (small sparkles/dots) symmetrically placed in corners

CRITICAL — READ THIS BEFORE DRAWING:
- The MAIN statement "{{title}}" is the ONE focal point. Nothing else competes.
- Statement MUST be horizontally centered (equal left/right margins).
- DO NOT add side panels, multi-columns, or supplementary cards.
- This is a SINGLE BIG MESSAGE slide, not an info-dense one.

✗ ABSOLUTELY FORBIDDEN on this slide:
  ✗ Numbered lists (1, 2, 3, 4, 5 / ①②③④⑤)
  ✗ Bullet points or vertical item lists
  ✗ Cards or boxes containing sub-items
  ✗ Step badges, ranking badges
  ✗ Any sequence of 3+ items aligned vertically
  ✗ Even if items / steps / numbered content appear in the input,
    IGNORE them entirely. Render ONLY the title statement.

Think of this slide as a "single sentence billboard" — one big sentence on a clean canvas.
```
