#!/usr/bin/env python3
"""
参考画像からスタイル特徴を抽出 (機械抽出)

使い方:
    python extract_style.py <image>
    python extract_style.py <image> --json
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

try:
    from PIL import Image, ImageStat
except ImportError:
    print("pip install pillow")
    sys.exit(1)


def luminance(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def extract_palette(img: Image.Image, n: int = 8) -> list[dict]:
    """主要色を抽出"""
    small = img.copy().convert("RGB")
    small.thumbnail((200, 200))
    pixels = list(small.getdata())
    counter = Counter(pixels)
    total = len(pixels)
    palette = []
    for rgb, count in counter.most_common(n):
        palette.append({
            "hex": "#{:02X}{:02X}{:02X}".format(*rgb),
            "rgb": list(rgb),
            "luminance": round(luminance(rgb), 1),
            "ratio_pct": round(count / total * 100, 2),
        })
    return palette


def classify_roles(palette: list[dict]) -> dict:
    """色の役割を推定"""
    if not palette:
        return {}
    sorted_by_ratio = sorted(palette, key=lambda c: c["ratio_pct"], reverse=True)
    roles = {"background": sorted_by_ratio[0]["hex"]}
    dark = [c for c in palette if c["luminance"] < 60]
    light = [c for c in palette if c["luminance"] > 200]
    mid = [c for c in palette if 60 <= c["luminance"] <= 200]
    if dark:
        roles["text_likely"] = dark[0]["hex"]
    if light:
        roles["highlight_likely"] = light[0]["hex"]
    if mid:
        mid_sorted = sorted(mid, key=lambda c: c["ratio_pct"], reverse=True)
        roles["accent_candidates"] = [c["hex"] for c in mid_sorted[:3]]
    return roles


def detect_aspect(img: Image.Image) -> str:
    w, h = img.size
    ratio = w / h
    candidates = {"16:9": 16/9, "4:3": 4/3, "1:1": 1.0, "9:16": 9/16}
    return min(candidates.items(), key=lambda kv: abs(kv[1] - ratio))[0]


def detect_density(img: Image.Image) -> str:
    """情報密度を推定"""
    try:
        from PIL import ImageFilter
    except ImportError:
        return "medium"
    gray = img.convert("L")
    gray.thumbnail((300, 300))
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_pixels = sum(1 for p in edges.getdata() if p > 50)
    total = edges.size[0] * edges.size[1]
    ratio = edge_pixels / total
    if ratio < 0.05: return "low"
    if ratio < 0.15: return "medium"
    if ratio < 0.25: return "high"
    return "very-high"


def estimate_mean_brightness(img: Image.Image) -> float:
    gray = img.convert("L")
    return ImageStat.Stat(gray).mean[0]


def build_style_brief(image_path: Path) -> dict:
    """スタイルブリーフを生成 (プロンプト合成用)"""
    img = Image.open(image_path)
    palette = extract_palette(img)
    roles = classify_roles(palette)
    aspect = detect_aspect(img)
    density = detect_density(img)
    brightness = estimate_mean_brightness(img)
    mood_brightness = "dark" if brightness < 80 else "light" if brightness > 180 else "mid"

    return {
        "source_image": str(image_path),
        "aspect_ratio": aspect,
        "density": density,
        "brightness_mood": mood_brightness,
        "color_palette": [c["hex"] for c in palette[:6]],
        "color_roles": roles,
        "prompt_hint": (
            f"Replicate the reference image's visual style: "
            f"background {roles.get('background', 'unknown')}, "
            f"text on {roles.get('text_likely', 'dark')}, "
            f"accents from {', '.join(roles.get('accent_candidates', [])[:3])}. "
            f"Density: {density}. Brightness: {mood_brightness}."
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=str)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Not found: {image_path}")
        sys.exit(1)

    style = build_style_brief(image_path)

    if args.json:
        print(json.dumps(style, ensure_ascii=False, indent=2))
    else:
        print(f"=== Style Brief: {image_path.name} ===")
        for k, v in style.items():
            if k != "prompt_hint":
                print(f"  {k}: {v}")
        print(f"\nPrompt Hint:")
        print(f"  {style['prompt_hint']}")


if __name__ == "__main__":
    main()
