#!/usr/bin/env python3
"""
参考画像の品質チェック

スライド生成時に「左寄り」「構図ずれ」などの問題を引き起こす
参考画像をあらかじめ検出して警告する。

チェック項目:
1. アスペクト比 (推奨 16:9 ≈ 1.6 - 2.0)
2. 上下/左右の黒帯 (レターボックス)
3. 左右の視覚的バランス
4. コンテンツの中心ズレ
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    from PIL import Image
    import numpy as np
except ImportError:
    print("pillow / numpy が必要です: pip install pillow numpy")
    sys.exit(1)


IDEAL_RATIO = 16 / 9
RATIO_TOLERANCE = (1.6, 2.0)
BLACK_THRESHOLD = 30
ASYMMETRY_THRESHOLD = 30
CENTER_OFFSET_THRESHOLD = 0.15


def detect_letterbox(arr):
    h, w = arr.shape
    band_size = max(1, min(h, w) // 20)
    return {
        "top": float(arr[:band_size, :].mean()),
        "bottom": float(arr[-band_size:, :].mean()),
        "left": float(arr[:, :band_size].mean()),
        "right": float(arr[:, -band_size:].mean()),
    }


def compute_content_center(arr):
    bg_brightness = float(np.median(arr))
    is_content = np.abs(arr.astype(float) - bg_brightness) > 30
    if not is_content.any():
        h, w = arr.shape
        return (w / 2, h / 2, False)
    ys, xs = np.where(is_content)
    return (float(xs.mean()), float(ys.mean()), True)


def validate(image_path: Path) -> dict:
    if not image_path.exists():
        return {"ok": False, "error": f"file not found: {image_path}", "warnings": []}

    img = Image.open(image_path).convert("L")
    arr = np.array(img)
    h, w = arr.shape
    warnings = []
    info = {"width": int(w), "height": int(h), "aspect_ratio": round(w / h, 3)}

    ratio = w / h
    if not (RATIO_TOLERANCE[0] <= ratio <= RATIO_TOLERANCE[1]):
        warnings.append({
            "level": "warning",
            "code": "aspect_ratio",
            "message": f"アスペクト比が16:9から外れています (現在: {ratio:.2f}, 推奨: {RATIO_TOLERANCE[0]}-{RATIO_TOLERANCE[1]})",
        })

    bands = detect_letterbox(arr)
    info["band_brightness"] = {k: round(v, 1) for k, v in bands.items()}
    if bands["top"] < BLACK_THRESHOLD and bands["bottom"] < BLACK_THRESHOLD:
        warnings.append({"level": "warning", "code": "letterbox_horizontal", "message": f"上下に黒帯 (レターボックス) が検出されました (top: {bands['top']:.1f}, bottom: {bands['bottom']:.1f})"})
    if bands["left"] < BLACK_THRESHOLD and bands["right"] < BLACK_THRESHOLD:
        warnings.append({"level": "warning", "code": "letterbox_vertical", "message": "左右に黒帯が検出されました"})

    left_half = arr[:, : w // 2]
    right_half = arr[:, w // 2:]
    left_std = float(left_half.std())
    right_std = float(right_half.std())
    info["lr_std"] = {"left": round(left_std, 1), "right": round(right_std, 1)}
    if abs(left_std - right_std) > ASYMMETRY_THRESHOLD:
        warnings.append({"level": "warning", "code": "lr_asymmetry", "message": f"左右の視覚バランスが大きく異なります (L std: {left_std:.1f}, R std: {right_std:.1f})"})

    cx, cy, found = compute_content_center(arr)
    if found:
        cx_offset = abs(cx - w / 2) / w
        cy_offset = abs(cy - h / 2) / h
        info["content_center"] = {"x_offset_ratio": round(cx_offset, 3), "y_offset_ratio": round(cy_offset, 3)}
        if cx_offset > CENTER_OFFSET_THRESHOLD:
            direction = "右" if cx > w / 2 else "左"
            warnings.append({"level": "warning", "code": "content_off_center_x", "message": f"コンテンツが横方向で{direction}に {cx_offset*100:.0f}% ずれています"})

    info["warnings"] = warnings
    info["ok"] = len(warnings) == 0
    info["score"] = max(0, 100 - len(warnings) * 20)
    return info


def print_human(result: dict):
    print(f"=== Reference Image Quality Check ===")
    print(f"Size: {result.get('width')}x{result.get('height')}  Aspect: {result.get('aspect_ratio')}  Score: {result.get('score', '?')}/100")
    warnings = result.get("warnings", [])
    if not warnings:
        print("OK: 参考画像は推奨条件を満たしています")
        return
    print(f"\n! {len(warnings)} 件の警告:")
    for w in warnings:
        print(f"  - [{w['code']}] {w['message']}")
    print("\n推奨対応:")
    print("  - 16:9 (アスペクト比 1.6-2.0) の画像を選ぶ")
    print("  - 黒帯・UI要素のないクリーンな画像を選ぶ")
    print("  - 中央に重心がある左右対称的な構図を選ぶ")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=str)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = validate(Path(args.image))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
