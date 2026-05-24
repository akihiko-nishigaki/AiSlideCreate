# Layout 29: warning-statement

## Trigger keywords
注意 / 警告 / NG / ダメ / 落とし穴 / 失敗 / 危険 / よくある間違い / warning / alert / 注意点

## Position rule
For warning about a critical pitfall or anti-pattern

## Visual structure
- WARNING badge top-left (red/orange, alert icon)
- Section context line above the warning
- Large ⚠ icon (huge, alert color)
- Big bold negative/warning statement, centered
- Small supporting subtext below

## Required content
- title: "警告・NG項目のテーマ"
- warning_text: "問題のメッセージ (NG項目)"
- subtitle: "(optional) 補足"

## Prompt template
```
LAYOUT: WARNING / NG ALERT slide (single critical warning).

STRUCTURE:
- Top-left: "注意" or "問題" or "NG" badge (red/orange, pill-shaped, with ⚠ icon)
- Center top: section context line "{{title}}" (medium-size, gray or muted)
- Center 60%: BIG WARNING BLOCK
  - Large ⚠ icon (80-100pt) in red/orange, positioned to the LEFT of the warning text
  - Or a circular red badge with × inside
  - To the right of icon: warning statement "{{warning_text}}" (60-80pt, bold)
  - The icon + text block as a whole is CENTERED on the canvas horizontally
- Below: smaller subtitle "{{subtitle}}" (40% smaller, muted, centered)
- Use warning colors: red, orange, dark accent

CRITICAL — READ THIS BEFORE DRAWING:
- This slide screams "BEWARE" - the warning is the focal point.
- Large alert icon (⚠ or ×) is mandatory, NOT optional.
- DO NOT use multi-columns. This is single-message slide.
- The icon + warning text "{{warning_text}}" block MUST be horizontally CENTERED.
- DO NOT add positive content. This is a NEGATIVE/PROBLEM slide.
- Compose with high-contrast warning colors but maintain readability.

✗ ABSOLUTELY FORBIDDEN on this slide:
  ✗ Numbered lists (1, 2, 3, 4 / ①②③④)
  ✗ Vertical bullet lists with multiple warning items
  ✗ Multiple warning rows stacked vertically with ⚠ icons each
  ✗ Card grids enumerating each warning
  ✗ Even if items / list / 4+ warnings appear in the input,
    SYNTHESIZE them into ONE consolidated warning statement.

Structure target:
       [注意 badge]
       small context line
       ╭───────────╮  HUGE
       │     ⚠     │  ←  ONE big alert icon + ONE warning sentence
       │  {{warning_text}}  │
       ╰───────────╯
       small subtitle (optional)

If the input has multiple warning items (e.g. "①競合避ける ②情報漏らさない ③..."),
the AI should NOT render them as 4 separate rows. Instead, render the consolidated
short statement (e.g. "守るべき4つのラインがある") as the single warning.
```
