# Layout 12: comparison-table

## Trigger keywords
比較 / 表 / table / 一覧表 / vs

## Position rule
When comparing 2+ items across multiple dimensions

## Visual structure
- Table with header row + data rows
- Highlight recommended column

## Required content
- title: "比較タイトル"
- headers: ["項目", "プランA", "プランB", "プランC"]
- rows: [["機能1", "✓", "✓", "✓"], ...]
- highlight_column: 2 (optional, 1-indexed)

## Prompt template
```
Create a 16:9 slide with COMPARISON TABLE.
Replicate reference image's STYLE.

LAYOUT:
- Top: title "{{title}}"
- Table:
  - Header row: {{headers}}
  - Data rows:
    {{#each rows}}{{this}}{{/each}}
- {{#if highlight_column}}Column {{highlight_column}} subtly highlighted{{/if}}
- Header row contrasting color
- Alternating row backgrounds for readability
```
