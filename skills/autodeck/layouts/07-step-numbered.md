# Layout 07: step-numbered

## Trigger keywords
ステップ / 手順 / ①②③ / step / 方法 / コツ / 順番

## Position rule
Anywhere when items have explicit ordering

## Visual structure
- Title at top
- Numbered list with large badges (01, 02, 03 or ①②③)
- Each step: number + title + description

## Required content
- title: "メインタイトル"
- steps: [{number, title, description}] (3-6 steps)

## Prompt template
```
Create a 16:9 slide with NUMBERED STEP LIST.
Replicate reference image's STYLE.

LAYOUT:
- Top CENTER (horizontally centered): title "{{title}}"
- Vertical step list, CENTERED as a block on the canvas:
  {{#each steps}}
  - Large number badge "{{number}}" + title "{{title}}" + description "{{description}}"
  {{/each}}
- The entire step list block is HORIZONTALLY CENTERED (equal left/right margins).
- Number badges align on a vertical centerline of the canvas, with title+desc to their right.
- Numbers prominent (circles, ~60pt).
- Clear vertical progression with equal spacing.
```
