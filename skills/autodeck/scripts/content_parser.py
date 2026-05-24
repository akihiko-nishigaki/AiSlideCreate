#!/usr/bin/env python3
"""
Excel/表形式 のコンテンツをパースしてスライド構造化データに変換

対応形式:
1. TSV (Tab-Separated Values) - Excelからコピペ
2. Pipe-separated (Markdown table) - | で区切り
3. 全角タブも一部対応

ヘッダー列の自動認識:
- タイトル / title
- 内容 / コンテンツ / content / body
- レイアウト / layout (オプション)
- 備考 / notes (オプション)

使い方:
    python content_parser.py --input content.tsv
    python content_parser.py --input content.txt --output parsed.json
    cat data.txt | python content_parser.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Optional


# ヘッダー名の正規化
HEADER_MAP = {
    "タイトル": "title",
    "title": "title",
    "見出し": "title",

    "内容": "body",
    "コンテンツ": "body",
    "content": "body",
    "body": "body",
    "本文": "body",
    "詳細": "body",

    "レイアウト": "layout",
    "layout": "layout",
    "タイプ": "layout",
    "型": "layout",

    "備考": "notes",
    "notes": "notes",
    "メモ": "notes",
    "補足": "notes",

    "id": "id",
    "ID": "id",
    "番号": "id",
    "#": "id",
}


def detect_separator(text: str) -> str:
    """区切り文字を自動判定"""
    lines = [l for l in text.split("\n") if l.strip()][:5]
    if not lines:
        return "\t"
    tab_count = sum(l.count("\t") for l in lines)
    pipe_count = sum(l.count("|") for l in lines)
    if tab_count > pipe_count:
        return "\t"
    if pipe_count > 0:
        return "|"
    return "\t"


def parse_table(text: str) -> list[dict]:
    """表形式テキストをパース"""
    separator = detect_separator(text)
    lines = [l.rstrip() for l in text.split("\n") if l.strip()]

    # マークダウン区切り行を除去 (---|---|---)
    lines = [l for l in lines if not re.match(r"^[\s|:\-]+$", l)]

    # 表形式ではない行(タイトル文、解説文)を除去
    # 区切り文字を2個以上含む行のみ「表行」とみなす
    table_lines = [l for l in lines if l.count(separator) >= 2]

    if len(table_lines) < 2:
        # フォールバック: 元のlinesから処理
        table_lines = lines

    lines = table_lines

    if len(lines) < 2:
        return []

    # ヘッダー行
    headers_raw = [c.strip() for c in lines[0].split(separator)]
    # パイプ形式の先頭・末尾空欄を除去
    if separator == "|":
        headers_raw = [h for h in headers_raw if h]

    # 正規化
    headers = []
    for h in headers_raw:
        normalized = HEADER_MAP.get(h.lower(), HEADER_MAP.get(h, h.lower()))
        headers.append(normalized)

    # データ行
    rows = []
    for line in lines[1:]:
        cells = [c.strip() for c in line.split(separator)]
        if separator == "|":
            cells = [c for c in cells if c or c == ""]
            if cells and cells[0] == "":
                cells = cells[1:]
            if cells and cells[-1] == "":
                cells = cells[:-1]

        if not any(cells):
            continue

        row = {}
        for i, h in enumerate(headers):
            if i < len(cells):
                row[h] = cells[i]
        rows.append(row)

    return rows


def parse_body_bullets(body: str) -> list[str]:
    """本文から箇条書きを抽出 (①②③ / 1. / - / ・)"""
    if not body:
        return []
    # 改行 or 各種ブレットで分割
    items = re.split(r"[\n\r]+|(?<=[①-⑳])\s*|(?<=^[1-9]\.)\s+|(?<=・)\s*", body)
    items = [i.strip() for i in items if i.strip()]
    # ブレットマークを除去
    cleaned = []
    for item in items:
        cleaned_item = re.sub(r"^[①-⑳1-9]\.?\s*", "", item)
        cleaned_item = re.sub(r"^[・\-\*]\s*", "", cleaned_item)
        if cleaned_item:
            cleaned.append(cleaned_item)
    return cleaned


def normalize_slide(row: dict) -> dict:
    """1行を統一スライド形式に変換"""
    slide = {
        "id": row.get("id", ""),
        "title": row.get("title", ""),
        "layout_hint": row.get("layout", "").strip().lower() or None,
        "notes": row.get("notes", ""),
        "body_raw": row.get("body", ""),
        "body_items": parse_body_bullets(row.get("body", "")),
    }
    return slide


def parse_content(text: str) -> dict:
    """メインパーサー: 表形式テキスト → スライド構造データ"""
    rows = parse_table(text)
    slides = [normalize_slide(r) for r in rows if r.get("title")]
    return {
        "slide_count": len(slides),
        "slides": slides,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str, help="入力ファイル (省略時はstdin)")
    parser.add_argument("--output", type=str, help="出力JSON (省略時はstdout)")
    args = parser.parse_args()

    if args.input:
        text = Path(args.input).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    parsed = parse_content(text)

    output_text = json.dumps(parsed, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(output_text, encoding="utf-8")
        print(f"[OK] Saved: {args.output}")
        print(f"  Slides: {parsed['slide_count']}")
    else:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
        print(output_text)


if __name__ == "__main__":
    main()
