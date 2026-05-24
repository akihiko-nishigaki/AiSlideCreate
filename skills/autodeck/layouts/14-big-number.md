# Layout 14: big-number

## Trigger keywords
数字 / 売上 / MAU / 億 / 万 / % / KPI / 実績

## Position rule
For one impactful number

## Visual structure
- One massive number (300pt+)
- Small label above
- Caption below
- Optional trend indicator (▲▼)

## Required content
- big_number: "¥10億"
- caption: "数字の意味"
- sub_label: "TRACTION" (optional)
- trend: "▲200% YoY" (optional)

## Prompt template
```
Create a 16:9 slide with BIG NUMBER impact.
Replicate reference image's STYLE.

LAYOUT:
- Top label: "{{sub_label}}" (small uppercase)
- CENTER: massive number "{{big_number}}" (300pt+, dominant)
- Below: caption "{{caption}}"
- Optional trend badge: "{{trend}}"
- 70%+ whitespace
- Number is the only focal point
```
