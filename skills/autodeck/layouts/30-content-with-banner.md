# Layout 30: content-with-banner

## Trigger keywords
ポイント+結論 / まとめバナー / 結論バナー / 要点+まとめ / takeaway

## Position rule
For info-rich slides that need a concluding banner at the bottom

## Visual structure
- Title at top (centered)
- Main content area (3 columns OR vertical checklist) in middle 60%
- Wide conclusion banner across bottom (horizontal rounded rect)

## Required content
- title: "メインタイトル"
- items: ["ポイント1", "ポイント2", "ポイント3"] (3-5 items)
- conclusion: "💡 結論: ..." (bottom banner message)

## Prompt template
```
LAYOUT: CONTENT WITH BOTTOM CONCLUSION BANNER.

STRUCTURE:
- Top 15%: title "{{title}}" (large, bold, centered horizontally)
- Middle 60%: main content area
  - Render items as either 3-column cards OR vertical checklist (auto-pick based on count)
  {{#each items}}
  - {{this}}
  {{/each}}
  - This block is HORIZONTALLY CENTERED with symmetric margins
- Bottom 20%: WIDE CONCLUSION BANNER
  - Horizontal pill/rounded-rectangle spanning ~80% of canvas width
  - CENTERED on canvas (equal left/right margins)
  - Inside: "💡 {{conclusion}}" (medium-bold, accent color background)
  - Light bulb icon (or other accent icon) at the left of the banner text

CRITICAL:
- Banner is the visual "takeaway" - distinct from main content area.
- Banner color must contrast with main content area background.
- Banner spans most of canvas width (~80%) and is horizontally centered.
- Top title, main content, banner — three distinct horizontal zones.
- All zones horizontally centered, no left-heavy composition.
```
