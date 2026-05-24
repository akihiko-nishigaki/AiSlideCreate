# Layout 26: photo-with-overlay

## Trigger keywords
背景写真 / ビジュアル重視 / 写真背景 / ヒーロー画像 / 全面写真 / hero-image

## Position rule
Anywhere for high-impact emotional slides

## Visual structure
- Full-width or large background photo
- Text overlay on top of photo
- Dark/light gradient for text readability
- Bold headline + optional subtitle

## Required content
- photo_subject: "写真の内容説明" (e.g., "海辺で笑う女性", "夜のオフィス")
- headline: "見出し"
- subtitle: "サブ" (optional)
- overlay_mood: "warm | cool | dramatic" (optional)

## Prompt template
```
LAYOUT: PHOTO HERO with TEXT OVERLAY (emotional visual impact).

STRUCTURE:
- Background: large/full photo of "{{photo_subject}}"
  - Photo fills 100% of slide (or 70-80% with frame)
  - Photo style: cinematic, high-quality
- Gradient overlay on photo
  - Bottom-up dark gradient (rgba(0,0,0,0.5)→transparent) for text readability
  - OR diagonal gradient depending on text placement
- Text overlay:
  - Headline: "{{headline}}" (bold, large, white or light color, 80pt+)
  - Sub: "{{subtitle}}" (medium, light, 32pt)
  - Position: center-bottom OR left-bottom, NOT center of photo
- Mood: {{overlay_mood}} (warm/cool/dramatic)

CRITICAL:
- The PHOTO is the dominant visual element (not text or cards).
- Distinct from text-with-image (which is 50/50 split).
- Distinct from cover-title (which uses solid/gradient background, not photo).
- Text must be readable - overlay gradient is mandatory.
- No card boxes, no list - just photo + text overlay.
- Emotional/atmospheric, not informational.
```
