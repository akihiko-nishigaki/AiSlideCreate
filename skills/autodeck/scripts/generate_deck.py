#!/usr/bin/env python3
"""
複数スライドを一括生成するデッキ生成スクリプト

使い方:
    # JSONファイル(content_parser.py の出力)から生成
    python generate_deck.py \
        --content-json parsed.json \
        --reference samples/blue-info.jpg \
        --output-dir output/myproject/

    # 表形式ファイル(TSV)から直接
    python generate_deck.py \
        --content-file content.tsv \
        --reference samples/blue-info.jpg \
        --output-dir output/

    # エンジン指定 + フォールバック
    python generate_deck.py ... --engine auto --fallback
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


SKILL_ROOT = Path(__file__).resolve().parent.parent
GENERATE_PY = SKILL_ROOT / "scripts" / "generate.py"


def parse_input(path: Path) -> dict:
    """入力ファイルから構造化データ取得"""
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    # それ以外は content_parser に渡す
    sys.path.insert(0, str(Path(__file__).parent))
    from content_parser import parse_content
    return parse_content(text)


def pick_layout(slide: dict, position: int, total: int) -> str:
    """レイアウト自動選択 (明示指定 > 内容から推定 > 位置ルール)"""
    if slide.get("layout_hint"):
        # 部分一致でレイアウトID解決
        hint = slide["layout_hint"]
        sys.path.insert(0, str(Path(__file__).parent))
        from pick_layouts import LAYOUT_KEYWORDS
        # 完全一致 (層ID部分)
        for layout_id in LAYOUT_KEYWORDS.keys():
            if hint in layout_id or layout_id.split("-", 1)[1].startswith(hint):
                return layout_id

    # 内容から推定
    sys.path.insert(0, str(Path(__file__).parent))
    from pick_layouts import pick_layout_for_slide
    text = slide.get("title", "") + " " + slide.get("body_raw", "")
    return pick_layout_for_slide(text, position, total)


def slide_to_content_dict(slide: dict) -> dict:
    """スライドデータをレイアウトに渡す content dict に変換"""
    return {
        "title": slide.get("title", ""),
        "subtitle": "",
        "body": slide.get("body_raw", ""),
        "items": slide.get("body_items", []),
        "notes": slide.get("notes", ""),
    }


def generate_one(
    slide: dict,
    position: int,
    total: int,
    reference: Path,
    output_dir: Path,
    engine: str,
    timeout: int,
    fallback: bool,
) -> dict:
    """1スライド生成"""
    import json
    layout = pick_layout(slide, position, total)
    output_path = output_dir / f"{position:02d}.png"

    # 構造化コンテンツをJSON文字列化して渡す
    content_dict = {
        "title": slide.get("title", ""),
        "body": slide.get("body_raw", ""),
        "items": slide.get("body_items", []),
        "notes": slide.get("notes", ""),
    }
    content_json_str = json.dumps(content_dict, ensure_ascii=False)

    cmd = [
        sys.executable,
        str(GENERATE_PY),
        "--layout", layout,
        "--reference", str(reference),
        "--output", str(output_path),
        "--engine", engine,
        "--timeout", str(timeout),
        "--content-json", content_json_str,
    ]
    if fallback:
        cmd.append("--fallback")

    print(f"\n========== Slide {position}/{total} [{layout}] ==========")
    print(f"  Title: {slide.get('title', '')[:60]}")

    start = time.time()
    result = subprocess.run(cmd, capture_output=False)
    elapsed = time.time() - start

    success = result.returncode == 0 and output_path.exists()
    return {
        "position": position,
        "title": slide.get("title", ""),
        "layout": layout,
        "output": str(output_path),
        "success": success,
        "elapsed_sec": round(elapsed, 1),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-json", type=str, help="content_parser出力JSON")
    parser.add_argument("--content-file", type=str, help="表形式入力ファイル(TSV/Pipe)")
    parser.add_argument("--reference", type=str, required=True)
    parser.add_argument("--output-dir", type=str, default=None,
                        help="出力先 (未指定なら config.json の output_root + タイムスタンプ)")
    parser.add_argument("--project-name", type=str, default=None,
                        help="プロジェクト名 (出力サブフォルダ名に使われる)")
    parser.add_argument("--engine", choices=["auto", "chatgpt", "gemini", "openai"], default="auto")
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--fallback", action="store_true")
    parser.add_argument("--start-from", type=int, default=1, help="N枚目から再開")
    args = parser.parse_args()

    # --output-dir 未指定なら config.json の output_root + タイムスタンプ
    if not args.output_dir:
        sys.path.insert(0, str(Path(__file__).parent))
        from config import make_project_dir
        project_dir = make_project_dir(args.project_name)
        args.output_dir = str(project_dir)
        print(f"出力先 (自動): {args.output_dir}")

    # 入力読込
    if args.content_json:
        data = parse_input(Path(args.content_json))
    elif args.content_file:
        data = parse_input(Path(args.content_file))
    else:
        print("--content-json or --content-file required")
        sys.exit(1)

    slides = data.get("slides", [])
    if not slides:
        print("No slides found in input")
        sys.exit(1)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    reference = Path(args.reference)

    # 入力JSON を画像と同じフォルダに保存 (再現性のため)
    input_copy_path = output_dir / "deck_input.json"
    input_copy_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"  Input saved: {input_copy_path}")

    # 元の入力ファイル (TSV) があればそれもコピー
    if args.content_file:
        src_file = Path(args.content_file)
        if src_file.exists():
            import shutil
            tsv_copy = output_dir / f"deck_input{src_file.suffix}"
            shutil.copy2(src_file, tsv_copy)
            print(f"  Original input copied: {tsv_copy}")

    print(f"=== Generating {len(slides)} slides ===")
    print(f"  Reference: {reference}")
    print(f"  Output: {output_dir}")
    print(f"  Engine: {args.engine}")

    results = []
    for i, slide in enumerate(slides, 1):
        if i < args.start_from:
            print(f"  Skip slide {i} (start-from {args.start_from})")
            continue

        result = generate_one(
            slide, i, len(slides),
            reference, output_dir,
            args.engine, args.timeout, args.fallback,
        )
        results.append(result)

        # 短いインターバル (レート制限回避)
        if i < len(slides):
            time.sleep(2)

    # サマリー出力
    success_count = sum(1 for r in results if r["success"])
    total_time = sum(r["elapsed_sec"] for r in results)

    print(f"\n========== 完了 ==========")
    print(f"成功: {success_count}/{len(results)}")
    print(f"合計時間: {round(total_time, 1)}秒")
    for r in results:
        mark = "[OK]" if r["success"] else "[NG]"
        title_safe = r['title'][:40].encode('cp932', errors='replace').decode('cp932', errors='replace')
        print(f"  {mark} {r['position']:2d}. [{r['layout']}] {title_safe} ({r['elapsed_sec']}s)")

    # 結果JSON
    summary_path = output_dir / "deck_summary.json"
    summary_path.write_text(
        json.dumps({"results": results, "total_time": total_time}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\nサマリー: {summary_path}")


if __name__ == "__main__":
    main()
