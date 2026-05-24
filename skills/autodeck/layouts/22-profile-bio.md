# Layout 22: profile-bio

## Trigger keywords
プロフィール / 講師紹介 / 著者紹介 / 自己紹介 / profile / 経歴 / about me

## Position rule
Anywhere when introducing a person

## Visual structure
- Person photo (circle or rounded square) on one side
- Name + title prominently displayed
- Brief bio with credentials/achievements
- Optional: social links, contact info

## Required content
- name: "氏名"
- title: "肩書き" (e.g., 代表/講師/CEO)
- photo: "写真のイメージ説明" (e.g., 笑顔の女性, スーツの男性)
- bio_points: ["経歴1", "経歴2", "経歴3"]
- social: "@handle" (optional)

## Prompt template
```
LAYOUT: PROFILE / BIO slide (person introduction).

STRUCTURE:
- Left 40% or right 40%: large person photo
  - Circular crop OR rounded-square crop
  - Soft shadow or decorative border
  - Photo description: "{{photo}}"
- Other 60%: text section
  - "PROFILE" or "講師紹介" small label (top, accent color)
  - Name: "{{name}}" (large, bold, 60pt+)
  - Title: "{{title}}" (medium, accent color, 28pt)
  - Bio bullet list (3-5 short items with check or dot bullets):
    {{#each bio_points}}
    ・ {{this}}
    {{/each}}
  - Optional: "{{social}}" at bottom (small)

CRITICAL:
- This is a PERSONAL profile, NOT a content slide.
- Photo MUST be prominent (40%+ of slide width).
- Name is the most prominent text element.
- Bio is concise (1-line items, not paragraphs).
- Layout is asymmetric (photo on one side, text on other).
- Do NOT make it look like a card grid or step list.
```
