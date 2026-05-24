# Layout 11: pros-cons

## Trigger keywords
メリット / デメリット / 長所 / 短所 / pros / cons / 利点 / 欠点

## Position rule
Anywhere for balanced analysis

## Visual structure
- Two panels: left = Pros (green ✓), right = Cons (red ✗)
- Or top = Pros, bottom = Cons
- Equal weight

## Required content
- title: "比較タイトル"
- pros: ["メリット1", "メリット2", ...]
- cons: ["デメリット1", "デメリット2", ...]

## Prompt template
```
Create a 16:9 slide with PROS/CONS comparison.
Replicate reference image's STYLE.

LAYOUT:
- Top: title "{{title}}"
- Left panel (Pros):
  {{#each pros}}✓ {{this}}{{/each}}
- Right panel (Cons):
  {{#each cons}}✗ {{this}}{{/each}}
- Equal weight, symmetric
- Green tone for pros, red tone for cons (subtle)
```
