#!/usr/bin/env python3
"""
複数の候補画像から「最もバランスの取れた1枚」を選択する

判定基準:
1. 左右対称性 (左半分 vs 右半分の鏡像差)
2. コンテンツ中心ズレ (重心が画面中央に近いか)
3. 余白対称性 (上下左右の余白比較)
"""
from __future__ import annotations

import argparse
import json
import shutil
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


def symmetry_score(arr) -> float:
    h, w = arr.shape
    half = w // 2
    left = arr[:, :half].astype(int)
    right_flipped = np.fliplr(arr[:, w - half:]).astype(int)
    diff = np.abs(left - right_flipped).mean()
    return float(255.0 - diff)


def center_score(arr) -> float:
    h, w = arr.shape
    bg = float(np.median(arr))
    is_content = np.abs(arr.astype(float) - bg) > 30
    if not is_content.any():
        return 50.0
    ys, xs = np.where(is_content)
    cx = float(xs.mean())
    cy = float(ys.mean())
    x_offset = abs(cx - w / 2) / w
    y_offset = abs(cy - h / 2) / h
    return float(100.0 - (x_offset + y_offset) * 100.0)


def margin_score(arr) -> float:
    h, w = arr.shape
    band_h = max(1, h // 10)
    band_w = max(1, w // 10)
    bg = float(np.median(arr))
    top = float(np.abs(arr[:band_h, :].astype(float) - bg).mean())
    bottom = float(np.abs(arr[-band_h:, :].astype(float) - bg).mean())
    left = float(np.abs(arr[:, :band_w].astype(float) - bg).mean())
    right = float(np.abs(arr[:, -band_w:].astype(float) - bg).mean())
    return float(100.0 - (abs(left - right) + abs(top - bottom)))


def evaluate(image_path: Path) -> dict:
    img = Image.open(image_path).convert("L")
    arr = np.array(img)
    s_sym = symmetry_score(arr)
    s_center = center_score(arr)
    s_margin = margin_score(arr)
    total = s_sym * 0.3 + s_center * 0.5 + s_margin * 0.2
    return {
        "path": str(image_path),
        "symmetry": round(s_sym, 2),
        "center": round(s_center, 2),
        "margin": round(s_margin, 2),
        "total": round(total, 2),
    }


def select_best(image_paths):
    scores = [evaluate(Path(p)) for p in image_paths]
    scores.sort(key=lambda s: s["total"], reverse=True)
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("images", nargs="+")
    parser.add_argument("--copy-to", type=str)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if len(args.images) < 1:
        print("少なくとも1枚の画像が必要です")
        return 1
    scores = select_best(args.images)
    best = scores[0]
    if args.copy_to:
        dest = Path(args.copy_to)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(best["path"], dest)
        if not args.json:
            print(f"[OK] Best copied: {best['path']} -> {dest}")
    if args.json:
        print(json.dumps({"best": best, "all": scores}, ensure_ascii=False, indent=2))
    else:
        print(f"=== Candidate Selection (n={len(scores)}) ===")
        for i, s in enumerate(scores):
            mark = "★ BEST" if i == 0 else "      "
            print(
                f"  {mark}  total={s['total']:6.2f}  "
                f"sym={s['symmetry']:6.2f} center={s['center']:6.2f} margin={s['margin']:6.2f}  "
                f"{Path(s['path']).name}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
