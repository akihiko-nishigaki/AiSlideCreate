# Layout 10: before-after

## Trigger keywords
Before / After / 前後 / 改善 / 変化 / 効果 / vs

## Position rule
Anywhere for showing transformation

## Visual structure
- Left panel: BEFORE (red/negative tint)
- Center arrow → or "VS"
- Right panel: AFTER (green/positive tint)
- Optional improvement % at bottom

## Required content
- title: "変化のタイトル"
- before: {label, items[]}
- after: {label, items[]}
- improvement: "+XX%" (optional)

## Prompt template
```
Create a 16:9 slide with BEFORE/AFTER comparison.
Replicate reference image's STYLE.

LAYOUT:
- Top: title "{{title}}"
- Left panel "BEFORE" ({{before.label}}):
  {{#each before.items}}× {{this}}{{/each}}
- Center: arrow → or "VS"
- Right panel "AFTER" ({{after.label}}):
  {{#each after.items}}✓ {{this}}{{/each}}
- Optional bottom: improvement badge "{{improvement}}"
- Left uses cool/negative tones, right uses warm/positive tones
```
