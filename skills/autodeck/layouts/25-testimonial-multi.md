# Layout 25: testimonial-multi

## Trigger keywords
複数の声 / 受講生の声 / 推薦 / お客様の声(複数) / 実績 / testimonials / reviews

## Position rule
For social proof showing multiple endorsements

## Visual structure
- Title at top ("受講生の声" etc.)
- 3-4 testimonial cards in a row
- Each card: avatar + name + role + quote (short)
- Optional: star rating

## Required content
- title: "受講生の声" or "推薦" etc.
- testimonials: [{name, role, avatar_description, quote, rating?}] (3-4 entries)

## Prompt template
```
LAYOUT: MULTI-TESTIMONIAL grid (social proof, NOT single quote).

STRUCTURE:
- Top 15%: title "{{title}}" (bold)
- Middle 75%: {{testimonials.length}} testimonial cards arranged HORIZONTALLY
  - Each card structure:
    * Circular avatar at top (60-80px diameter)
    * Name "{{name}}" (bold, medium)
    * Role "{{role}}" (small, muted)
    * Optional star rating ★★★★★
    * Quote text (short, 2-3 lines max, italic optional)
    * Quote marks " or speech bubble decoration
  - Cards: equal width, soft shadow, white/cream background
  - Spacing: 16-24px between cards

TESTIMONIALS:
{{#each testimonials}}
- {{name}} ({{role}}): "{{quote}}"
{{/each}}

CRITICAL:
- MULTIPLE testimonials side-by-side (NOT a single big quote).
- Each testimonial has visual identity (avatar makes each unique).
- Distinct from quote-emphasis (single hero quote).
- Grid layout, not vertical list.
- Use real-looking but generic avatars (no copyrighted faces).
```
