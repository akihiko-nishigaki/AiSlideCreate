#!/usr/bin/env python3
"""
OpenAI API ベースの画像生成 (gpt-image-1)

ブラウザ自動操作の代替として、OpenAI公式API経由で gpt-image-1
(ChatGPT image 2.0 と同じモデル) を呼び出す。

使い方:
    # 通常生成
    python openai_api.py \
        --prompt "..." \
        --output output/slide.png

    # 参考画像付き (image-to-image)
    python openai_api.py \
        --prompt "..." \
        --reference-image samples/blue-info.jpg \
        --output output/slide.png

API キー設定 (いずれか):
    1. 環境変数: $env:OPENAI_API_KEY="sk-..."
    2. ファイル: ~/.claude/skills/autodeck/data/openai_key.txt
"""
from __future__ import annotations

import argparse
import base64
import os
import sys
import time
from pathlib import Path
from typing import Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    from openai import OpenAI
except ImportError:
    print("openai SDK が未インストールです:")
    print("  pip install openai>=1.0")
    sys.exit(1)


SKILL_ROOT = Path(__file__).resolve().parent.parent
KEY_FILE = SKILL_ROOT / "data" / "openai_key.txt"

DEFAULT_MODEL = "gpt-image-1"
DEFAULT_SIZE = "1536x1024"  # 16:9 近似
DEFAULT_QUALITY = "high"  # 日本語の文字精度・指示追従性を優先。medium だと細部の文字が崩れることあり


def load_api_key() -> Optional[str]:
    """環境変数 → キーファイルの順で API キーを取得"""
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key.strip()
    if KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
        if key:
            return key
    return None


def save_image_from_b64(b64_data: str, output_path: Path) -> bool:
    """base64 文字列を画像として保存"""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(base64.b64decode(b64_data))
        return True
    except Exception as e:
        print(f"   ! Save failed: {e}")
        return False


def generate_text_to_image(
    client: OpenAI,
    prompt: str,
    output_path: Path,
    size: str = DEFAULT_SIZE,
    quality: str = DEFAULT_QUALITY,
    model: str = DEFAULT_MODEL,
) -> bool:
    """text-to-image 生成"""
    print(f"   -> Model: {model} / Size: {size} / Quality: {quality}")
    print(f"   -> Generating (text-to-image)...")
    start = time.time()
    try:
        resp = client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            quality=quality,
            n=1,
        )
        elapsed = time.time() - start
        print(f"   -> Generated in {elapsed:.1f}s")
        b64 = resp.data[0].b64_json
        return save_image_from_b64(b64, output_path)
    except Exception as e:
        print(f"   ! API error: {e}")
        return False


def generate_with_reference(
    client: OpenAI,
    prompt: str,
    reference_image: Path,
    output_path: Path,
    size: str = DEFAULT_SIZE,
    quality: str = DEFAULT_QUALITY,
    model: str = DEFAULT_MODEL,
) -> bool:
    """image-to-image 生成 (gpt-image-1 の edit API を使用)"""
    print(f"   -> Model: {model} / Size: {size} / Quality: {quality}")
    print(f"   -> Reference: {reference_image.name}")
    print(f"   -> Generating (image-to-image)...")
    start = time.time()
    try:
        with open(reference_image, "rb") as f:
            resp = client.images.edit(
                model=model,
                image=f,
                prompt=prompt,
                size=size,
                quality=quality,
                n=1,
            )
        elapsed = time.time() - start
        print(f"   -> Generated in {elapsed:.1f}s")
        b64 = resp.data[0].b64_json
        return save_image_from_b64(b64, output_path)
    except Exception as e:
        print(f"   ! API error: {e}")
        # フォールバック: text-to-image (参考画像のスタイルをプロンプトで補強)
        print(f"   -> Fallback to text-to-image")
        return generate_text_to_image(
            client, prompt, output_path, size, quality, model
        )


def generate_with_openai(
    prompt: str,
    output_path: str,
    reference_image: Optional[Path] = None,
    size: str = DEFAULT_SIZE,
    quality: str = DEFAULT_QUALITY,
    model: str = DEFAULT_MODEL,
) -> bool:
    """OpenAI API 画像生成エントリポイント"""
    print(f"=== OpenAI API image generation ===")
    print(f"   Prompt: {prompt[:80]}...")
    print(f"   Output: {output_path}")

    key = load_api_key()
    if not key:
        print()
        print("API キーが設定されていません。以下のいずれかで設定してください:")
        print()
        print("  方式1 (推奨・環境変数):")
        print("    Windows PowerShell:")
        print('      $env:OPENAI_API_KEY = "sk-..."')
        print("    Mac/Linux:")
        print('      export OPENAI_API_KEY="sk-..."')
        print()
        print("  方式2 (ファイル):")
        print(f"    {KEY_FILE} に sk-... を1行で保存")
        print()
        print("API キー取得: https://platform.openai.com/api-keys")
        return False

    client = OpenAI(api_key=key)
    out_path = Path(output_path)

    if reference_image and reference_image.exists():
        return generate_with_reference(
            client, prompt, reference_image, out_path, size, quality, model
        )
    else:
        return generate_text_to_image(
            client, prompt, out_path, size, quality, model
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", required=True, help="生成プロンプト")
    parser.add_argument("--output", default="output/slide.png", help="出力先")
    parser.add_argument("--reference-image", type=str, help="参考画像パス")
    parser.add_argument("--size", default=DEFAULT_SIZE,
                        choices=["1024x1024", "1536x1024", "1024x1536"],
                        help="出力サイズ (デフォルト: 1536x1024 ≈ 16:9)")
    parser.add_argument("--quality", default=DEFAULT_QUALITY,
                        choices=["low", "medium", "high", "auto"],
                        help="品質 (デフォルト: high)")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help="モデル名 (デフォルト: gpt-image-1)")
    parser.add_argument("--n-candidates", type=int, default=1,
                        help="N回生成しベストを選択 (デフォルト1, 推奨3, 最大5)")
    parser.add_argument("--timeout", type=int, default=120,
                        help="互換性のため (内部では未使用)")
    args = parser.parse_args()

    ref = Path(args.reference_image) if args.reference_image else None
    if ref and not ref.exists():
        print(f"参考画像が見つかりません: {ref}")
        return 1

    n = max(1, min(args.n_candidates, 5))
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if n == 1:
        ok = generate_with_openai(
            prompt=args.prompt,
            output_path=args.output,
            reference_image=ref,
            size=args.size,
            quality=args.quality,
            model=args.model,
        )
        if ok:
            print(f"\n[OK] Saved: {args.output}")
            return 0
        return 1

    # N候補生成
    print(f"\n=== Generating {n} candidates for selection ===")
    candidate_paths = []
    for i in range(1, n + 1):
        c_path = out_path.with_name(f"{out_path.stem}_cand{i}{out_path.suffix}")
        print(f"\n--- Candidate {i}/{n} ---")
        ok = generate_with_openai(
            prompt=args.prompt,
            output_path=str(c_path),
            reference_image=ref,
            size=args.size,
            quality=args.quality,
            model=args.model,
        )
        if ok and c_path.exists():
            candidate_paths.append(str(c_path))
        else:
            print(f"   ! candidate {i} failed, skipping")

    if not candidate_paths:
        print(f"\n[NG] All candidates failed")
        return 1

    # ベスト選定
    print(f"\n=== Selecting best from {len(candidate_paths)} candidates ===")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from select_best import select_best
        import shutil as _sh
        scores = select_best(candidate_paths)
        best = scores[0]
        _sh.copy2(best["path"], out_path)
        for i, s in enumerate(scores):
            mark = "★ BEST" if i == 0 else "      "
            print(
                f"  {mark}  total={s['total']:6.2f}  "
                f"sym={s['symmetry']:6.2f} center={s['center']:6.2f} margin={s['margin']:6.2f}  "
                f"{Path(s['path']).name}"
            )
        print(f"\n[OK] Best saved as primary: {out_path}")
        return 0
    except Exception as e:
        print(f"   ! selection failed: {e}, using first candidate")
        import shutil as _sh
        _sh.copy2(candidate_paths[0], out_path)
        return 0


if __name__ == "__main__":
    sys.exit(main())
