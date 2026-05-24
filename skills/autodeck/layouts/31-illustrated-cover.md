# Layout 31: illustrated-cover

## Trigger keywords
イラスト表紙 / イラスト系 / キャラ装飾 / SNS表紙 / 漫画タイトル / illustrated / hashtag-cover

## Position rule
Alternative cover slide for casual / SNS / social content where character illustrations and hashtags create energy

## Visual structure
- Comic-style giant title in center
- Character illustrations on both left and right (symmetric)
- Hashtag chips below title
- Optional "解決!" or accent label above title
- Decorative motifs (sparkles, comic balloons)

## Required content
- title: "メインタイトル (漫画風強調)"
- subtitle: "(optional) サブタイトル"
- hashtags: ["#タグ1", "#タグ2", "#タグ3"] (2-4 tags)
- accent_label: "(optional) ズバリ解決! のようなアクセント語"

## Prompt template
```
LAYOUT: ILLUSTRATED / SNS-style cover slide (energetic & casual).

STRUCTURE:
- Center: HUGE comic-style title "{{title}}"
  - 100-150pt, bold, with thick outline or shadow
  - Horizontally CENTERED on canvas
  - Multi-line allowed if title is long; each line centered
- Above title (optional): small accent label "{{accent_label}}" if provided
  - Pill-shaped, bright accent color
- Below title: subtitle "{{subtitle}}" if provided (smaller, gray)
- Below subtitle: hashtag chips, horizontally CENTERED row
  {{#each hashtags}}
  - {{this}} (pill-shaped chip)
  {{/each}}
- Character illustrations placed SYMMETRICALLY on both sides:
  - Left side: 1-2 small character illustrations (thinking, pointing)
  - Right side: 1-2 small character illustrations (reacting, ideating)
  - The characters frame the title without overlapping it
- Decorative motifs (sparkles ✨, comic action balloons) sprinkled symmetrically in corners
- Background: clean (single color or subtle pattern)

CRITICAL:
- This is a high-energy COVER slide for casual/SNS content
- The title is the focal point; everything else frames it symmetrically
- LEFT-RIGHT SYMMETRY of character placements is mandatory
- Hashtag chips MUST be horizontally centered as a row
- DO NOT cluster all illustrations on one side
- Distinct from 01-cover-title which is minimal/professional
```
