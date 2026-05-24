# Layout 17: process-flow

## Trigger keywords
フロー / プロセス / 流れ / アーキテクチャ / 仕組み / 連携 / workflow

## Position rule
For multi-stage processes with relationships

## Visual structure
- Multiple boxes/nodes
- Arrows connecting them
- Can have branches/loops

## Required content
- title: "フロータイトル"
- nodes: [{id, label, icon?, color?}]
- connections: [{from, to, label?}]
- layout: "horizontal|vertical|branching"

## Prompt template
```
Create a 16:9 slide with PROCESS FLOW DIAGRAM.
Replicate reference image's STYLE.

LAYOUT (HORIZONTAL FLOW — strongly preferred):
- Top CENTER (horizontally centered): title "{{title}}"
- Middle 50%: HORIZONTAL row of boxes connected by arrows
  - Each box: short label (e.g. icon + 1 word)
  - 3-5 boxes maximum, arranged LEFT to RIGHT
  - Arrows "→" between boxes (visible, accent color)
  - Each box small (~150x150px), evenly spaced
  - The entire flow row is horizontally CENTERED on canvas

  Example structure:
    [ステップ1] → [ステップ2] → [ステップ3] → [ステップ4]

- Each box has a short label "{{label}}" (and optional small icon).
- Optional small caption below each box.
- Color-coded boxes if useful.

✗ ABSOLUTELY FORBIDDEN on this slide:
  ✗ Vertical list of steps stacked top-to-bottom
  ✗ Numbered bullets in a column (① ↓ ② ↓ ③)
  ✗ Long sentences inside boxes (keep boxes SHORT)
  ✗ Even if items / steps appear in the input,
    arrange them HORIZONTALLY with arrows, NEVER vertically.

CRITICAL:
- The flow direction is LEFT-TO-RIGHT (horizontal).
- Arrows must be clearly visible between boxes.
- Title is centered at top, flow row is centered in middle.
- Symmetric left-right margins.
```
