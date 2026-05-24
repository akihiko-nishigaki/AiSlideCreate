# Layout 15: data-chart

## Trigger keywords
グラフ / chart / 推移 / データ / 統計 / 分析 / 売上推移

## Position rule
For data visualization

## Visual structure
- Left 60%: chart (bar/line/pie/area)
- Right 35%: insights/conclusion

## Required content
- title: "グラフタイトル"
- chart_type: "bar|line|pie|area"
- data_description: "データの内容説明"
- insights: ["洞察1", "洞察2"]
- conclusion: "結論"

## Prompt template
```
Create a 16:9 slide with DATA VISUALIZATION.
Replicate reference image's STYLE.

LAYOUT:
- Top: title "{{title}}"
- Left 60%: {{chart_type}} chart showing "{{data_description}}"
  - Axis labels visible
  - Colors match reference style
- Right 35%: insights section:
  {{#each insights}}• {{this}}{{/each}}
  Bottom highlight: "{{conclusion}}"
- Chart is accurate and professional
```
