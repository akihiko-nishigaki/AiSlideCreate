# Layout 24: pricing-offer

## Trigger keywords
価格 / 料金 / プラン / オファー / 特別価格 / 値引き / 限定 / pricing / offer

## Position rule
For sales/conversion slides showing deals

## Visual structure
- Strike-through original price
- Bold discounted price
- Optional countdown or limited indicator
- Bonus/benefits list
- Strong CTA at bottom

## Required content
- product_name: "商品名"
- original_price: "通常¥XX,XXX"
- discounted_price: "特別¥X,XXX"
- urgency: "今だけ" "限定100名" (optional)
- bonuses: ["特典1", "特典2", "特典3"]
- cta_text: "申込みボタン文言"

## Prompt template
```
LAYOUT: PRICING / OFFER slide (sales conversion focus).

STRUCTURE:
- Top: product name "{{product_name}}" (medium, bold)
- Top-right corner: urgency badge "{{urgency}}" (red/orange accent, pill shape)
- Center - PRICING BLOCK:
  - "通常価格" label + "{{original_price}}" with STRIKE-THROUGH (gray, medium)
  - Arrow ↓ or → between
  - "特別価格" label + "{{discounted_price}}" (HUGE, accent color, 120pt+, bold)
- Below pricing: bonus list section
  - Header: "豪華特典" or "BONUSES"
  - {{#each bonuses}}
    ✓ {{this}} (with checkmark)
    {{/each}}
- Bottom: large CTA button "{{cta_text}}" (high contrast, button-shaped)

CRITICAL:
- The DISCOUNTED PRICE must be the most dominant element (huge size).
- Strike-through on original price is mandatory.
- Use sale colors: red, gold, orange for urgency.
- Bonuses list reinforces value.
- This is a SALES slide, NOT a feature comparison.
- Distinct from comparison-table (which compares plans, not offers).
```
