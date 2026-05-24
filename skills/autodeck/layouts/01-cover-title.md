# Layout 01: cover-title

## Trigger keywords (auto-select)
表紙 / タイトル / カバー / 冒頭 / オープニング / cover / title

## Position rule
**MUST be slide 1 if present in deck**

## Visual structure
- Massive centered title (huge, dominant)
- Optional 1-line subtitle below (short, only if provided)
- Optional small presenter/date info at bottom
- Generous whitespace (60%+ empty) — this is a COVER, NOT a content slide

## Required content
- title: "メインタイトル"
- subtitle: "(optional) 1行サブタイトル"
- presenter: "(optional) 発表者名"
- date: "(optional) 日付"

## Prompt template
```
Create a 16:9 presentation COVER slide (1920x1080).
Replicate the reference image's STYLE (colors, fonts, decorations) ONLY.

═══════════════════════════════════════════════
ABSOLUTE RULES FOR COVER SLIDE — READ FIRST
═══════════════════════════════════════════════

This is a MINIMAL TITLE PAGE. Render ONLY the title (and optional subtitle).

✓ ALLOWED on this slide:
  - "{{title}}" as the dominant, MASSIVE centered headline (100-150pt+, bold)
  - "{{subtitle}}" as ONE short line directly under the title (smaller, muted)
  - Optional tiny presenter/date text in a corner if provided
  - Decorative motifs (sparkles, icons) symmetrically placed in corners
  - Generous empty whitespace (60%+ of canvas)

✗ STRICTLY FORBIDDEN on this slide:
  ✗ Bullet lists, numbered lists, item lists (anything that looks like "1. xxx / 2. yyy")
  ✗ "①②③④⑤" or numbered badges or step indicators
  ✗ Cards, card grids, panels, columns of content
  ✗ Long body paragraphs or multi-line descriptions
  ✗ Icons with text labels arranged in rows/columns
  ✗ Tables, charts, diagrams, flow arrows
  ✗ Any sentence-level explanation, summary, or detail
  ✗ Even if the input includes items/body, DO NOT render them visually

The cover slide must look CLEAN and STRIKING:
  - Like a magazine cover or book title page
  - Title dominates the entire canvas
  - Vast empty space surrounds the title
  - Visually quiet — NO content density

LAYOUT specifics:
  - Title: huge, bold, horizontally CENTERED in the canvas
  - If subtitle exists: one line, smaller, centered under title
  - If presenter+date exist: small text at very bottom or corner
  - All elements horizontally CENTERED (no left-heavy bias)
  - Decorative elements symmetric (left-right mirror balance)

QUALITY:
  - Sharp Japanese text in Noto Sans JP (no garbled characters)
  - No pipe characters or separators when fields are missing
  - No black bars, no letterbox
```
