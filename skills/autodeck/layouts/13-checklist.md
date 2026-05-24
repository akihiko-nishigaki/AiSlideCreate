# Layout 13: checklist

## Trigger keywords
チェックリスト / 確認 / やること / TODO / 必須 / checklist

## Position rule
For verification or task lists

## Visual structure
- Title at top
- List with checkbox icons (☐ or ✓)
- Each item with brief description

## Required content
- title: "チェックリストタイトル"
- items: [{checked, text, note?}]

## Prompt template
```
Create a 16:9 slide with CHECKLIST.
Replicate reference image's STYLE.

LAYOUT:
- Top CENTER (horizontally centered): title "{{title}}"
- Vertical checklist, CENTERED as a block on the canvas:
  {{#each items}}
  - {{#if checked}}✓{{else}}☐{{/if}} {{text}} {{#if note}}— {{note}}{{/if}}
  {{/each}}
- The entire checklist block is HORIZONTALLY CENTERED (equal left/right margins).
- Checkboxes align on a vertical line, text starts at uniform indent to their right.
- Checkbox icons consistent style/color.
- Easy to scan with comfortable vertical spacing.
```
