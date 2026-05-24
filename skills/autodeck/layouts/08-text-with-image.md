# Layout 08: text-with-image

## Trigger keywords
解説 / 図解 / 説明 / image / 写真

## Position rule
When 1 main visual + text explanation

## Visual structure
- Left 50%: large image area (placeholder)
- Right 50%: title + text content
- Or reversed (image right, text left)

## Required content
- title: "見出し"
- body: "本文テキスト"
- image_position: "left" or "right"
- image_subject: "画像で表すべきもの"

## Prompt template
```
Create a 16:9 slide with TEXT + IMAGE side-by-side.
Replicate reference image's STYLE.

LAYOUT:
- {{image_position}} half: visual representation of "{{image_subject}}"
- Other half: title "{{title}}" + body text "{{body}}"
- Balanced 50/50 split
- Visual reinforces the text message
```
