# Layout 16: timeline

## Trigger keywords
タイムライン / 年表 / 歴史 / ロードマップ / 進化 / timeline

## Position rule
For chronological events

## Visual structure
- Horizontal (or vertical) line
- Milestone dots with year + label
- Past = solid, Future = dashed/lighter

## Required content
- title: "タイトル"
- orientation: "horizontal|vertical"
- events: [{year, title, description, current?, future?}]

## Prompt template
```
Create a 16:9 slide with TIMELINE.
Replicate reference image's STYLE.

LAYOUT:
- Top CENTER (horizontally centered): title "{{title}}"
- {{orientation}} timeline line, CENTERED on the canvas:
  {{#each events}}
  - {{year}}: {{title}} — {{description}}
    {{#if current}}[今ここ]{{/if}}
    {{#if future}}[予定]{{/if}}
  {{/each}}
- The timeline line spans across the canvas with symmetric left/right margins.
- Milestone dots evenly distributed along the line.
- Past events solid, future events dashed/lighter.
- Clear chronological direction.
```
