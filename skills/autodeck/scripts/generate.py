#!/usr/bin/env python3
"""
autodeck 統一エントリポイント

使い方:
    # 1スライド生成
    python generate.py \
        --content "AI副業の3つのコツ" \
        --reference samples/blue-info.jpg \
        --output output/slide.png

    # 複数スライド (YAML)
    python generate.py \
        --content-yaml deck.yaml \
        --reference samples/blue-info.jpg \
        --output-dir output/

    # エンジン指定
    python generate.py ... --engine chatgpt|gemini|auto
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


SKILL_ROOT = Path(__file__).resolve().parent.parent
LAYOUTS_DIR = SKILL_ROOT / "layouts"
CHATGPT_SCRIPT = SKILL_ROOT / "scripts" / "chatgpt_browser.py"
GEMINI_SCRIPT = SKILL_ROOT / "scripts" / "gemini_browser.py"
OPENAI_SCRIPT = SKILL_ROOT / "scripts" / "openai_api.py"
CHATGPT_SKILL_DIR = Path.home() / ".claude" / "skills" / "chatgpt-image2"
GEMINI_PROFILE = Path.home() / ".claude" / "skills" / "autodeck" / "data" / "gemini_profile"
OPENAI_KEY_FILE = SKILL_ROOT / "data" / "openai_key.txt"


def load_layout(layout_id: str) -> str:
    """レイアウト定義ファイル読込"""
    layout_path = LAYOUTS_DIR / f"{layout_id}.md"
    if not layout_path.exists():
        print(f"Layout not found: {layout_path}")
        sys.exit(1)
    return layout_path.read_text(encoding="utf-8")


def extract_prompt_template(layout_content: str) -> str:
    """レイアウトmdから ## Prompt template セクションを抽出"""
    lines = layout_content.split("\n")
    in_section = False
    in_code = False
    code_lines = []
    for line in lines:
        if line.startswith("## Prompt template"):
            in_section = True
            continue
        if in_section:
            if line.startswith("```") and not in_code:
                in_code = True
                continue
            if line.startswith("```") and in_code:
                break
            if in_code:
                code_lines.append(line)
    return "\n".join(code_lines)


def select_engine(engine: str) -> str:
    if engine != "auto":
        return engine
    # 自動: OpenAI APIキーがあれば最優先 (最速・最安定)
    if os.environ.get("OPENAI_API_KEY") or OPENAI_KEY_FILE.exists():
        return "openai"
    # 次点: Gemini認証済なら Gemini
    if GEMINI_PROFILE.exists() and any(GEMINI_PROFILE.iterdir()):
        return "gemini"
    return "chatgpt"


def run_chatgpt(prompt: str, output: Path, reference: Optional[Path], timeout: int) -> bool:
    cmd = [
        sys.executable,
        str(CHATGPT_SKILL_DIR / "scripts" / "run.py"),
        str(CHATGPT_SCRIPT),
        "--prompt", prompt,
        "--output", str(output),
        "--timeout", str(timeout),
    ]
    if reference:
        cmd.extend(["--reference-image", str(reference)])
    print(f"=== Engine: ChatGPT (browser) ===")
    result = subprocess.run(cmd, cwd=str(CHATGPT_SKILL_DIR))
    return result.returncode == 0


def run_gemini(prompt: str, output: Path, reference: Optional[Path], timeout: int) -> bool:
    cmd = [
        sys.executable,
        str(CHATGPT_SKILL_DIR / "scripts" / "run.py"),
        str(GEMINI_SCRIPT),
        "--prompt", prompt,
        "--output", str(output),
        "--timeout", str(timeout),
    ]
    if reference:
        cmd.extend(["--reference-image", str(reference)])
    print(f"=== Engine: Gemini (browser) ===")
    result = subprocess.run(cmd, cwd=str(CHATGPT_SKILL_DIR))
    return result.returncode == 0


def run_openai(prompt: str, output: Path, reference: Optional[Path], timeout: int, n_candidates: int = 1) -> bool:
    cmd = [
        sys.executable,
        str(OPENAI_SCRIPT),
        "--prompt", prompt,
        "--output", str(output),
        "--timeout", str(timeout),
        "--n-candidates", str(n_candidates),
    ]
    if reference:
        cmd.extend(["--reference-image", str(reference)])
    print(f"=== Engine: OpenAI API (gpt-image-1) / candidates={n_candidates} ===")
    result = subprocess.run(cmd)
    return result.returncode == 0


def validate_reference_image(ref_path: Path) -> dict:
    """参考画像を検証し警告があれば標準出力に表示"""
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from validate_reference import validate, print_human
        result = validate(ref_path)
        if result.get("warnings"):
            print()
            print_human(result)
            print()
        return result
    except Exception as e:
        print(f"   ! reference validation skipped: {e}")
        return {"ok": True, "warnings": []}


def build_full_prompt(layout_template: str, style_brief: dict, content: dict) -> str:
    """マスタープロンプト + レイアウト + スタイル + コンテンツ を合成 (v2: レイアウト優先)"""
    import re

    # === レイアウト命令 (テンプレ内の変数を置換) ===
    filled = layout_template
    for k, v in content.items():
        if isinstance(v, (str, int, float)):
            filled = filled.replace(f"{{{{{k}}}}}", str(v))
        elif isinstance(v, list):
            joined = "\n  ".join(f"- {item}" for item in v)
            filled = filled.replace(f"{{{{{k}}}}}", joined)
    # 未置換のプレースホルダ除去
    filled = re.sub(r"\{\{#each [\w_.]+\}\}[\s\S]*?\{\{/each\}\}", "", filled)
    filled = re.sub(r"\{\{#if [\w_.]+\}\}[\s\S]*?\{\{/if\}\}", "", filled)
    filled = filled.replace("{{else}}", "")
    filled = re.sub(r"\{\{[\w_.]+\}\}", "", filled)
    filled = re.sub(r"\n{3,}", "\n\n", filled)

    # === [PART 1] LAYOUT (最優先・最初に配置) ===
    layout_section = (
        "═══════════════════════════════════════════════\n"
        "PART 1: LAYOUT REQUIREMENT (MUST FOLLOW EXACTLY)\n"
        "═══════════════════════════════════════════════\n"
        f"{filled}\n"
        "\n"
        "CRITICAL LAYOUT RULES:\n"
        "- The layout structure above is MANDATORY.\n"
        "- Each section/element must be positioned as described.\n"
        "- The number of cards, items, columns MUST match exactly.\n"
        "- Do NOT improvise a different composition.\n"
        "\n"
    )

    # === [PART 2] STYLE (色・フォント・装飾のみ) ===
    style_section = (
        "═══════════════════════════════════════════════\n"
        "PART 2: STYLE GUIDE (visual treatment only)\n"
        "═══════════════════════════════════════════════\n"
        f"{style_brief.get('prompt_hint', '')}\n"
        "\n"
        "⚠️ STRICT SCOPE — the attached reference image is for STYLE ONLY.\n"
        "   COPY THESE from reference:\n"
        "     ✓ Colors (background, text, accents)\n"
        "     ✓ Fonts and typography weight/proportions\n"
        "     ✓ Decorative motifs (sparkles, stars, icons style)\n"
        "     ✓ Mood and atmosphere\n"
        "   DO NOT COPY from reference:\n"
        "     ✗ Overall composition / arrangement / framing\n"
        "     ✗ Element positions (left/right/top/bottom alignment)\n"
        "     ✗ Asymmetry, off-center placement, left-heavy bias\n"
        "     ✗ Letterbox bars, black borders, cropping\n"
        "     ✗ Position of decorative elements (place YOUR OWN symmetrically)\n"
        "   → PART 1 LAYOUT is the ONLY source of truth for STRUCTURE & POSITIONING.\n"
        "\n"
    )

    # === [PART 3] CONTENT ===
    content_lines = [
        "═══════════════════════════════════════════════",
        "PART 3: CONTENT TO RENDER (verbatim)",
        "═══════════════════════════════════════════════",
    ]
    if content.get("title"):
        content_lines.append(f"- Title: {content['title']}")
    if content.get("subtitle"):
        content_lines.append(f"- Subtitle: {content['subtitle']}")
    if content.get("body"):
        content_lines.append(f"- Body: {content['body']}")
    if content.get("items"):
        content_lines.append("- Items / bullet points (render each as a distinct visual element):")
        for item in content["items"]:
            content_lines.append(f"    - {item}")
    if content.get("notes"):
        content_lines.append(f"- Notes (context only, do not render): {content['notes']}")
    content_section = "\n".join(content_lines) + "\n\n"

    # === [PART 4] QUALITY ===
    quality = (
        "═══════════════════════════════════════════════\n"
        "PART 4: OUTPUT REQUIREMENTS\n"
        "═══════════════════════════════════════════════\n"
        "- 16:9 aspect ratio (1920x1080), fill the entire canvas edge-to-edge\n"
        "- Sharp Noto Sans JP for Japanese text (no garbled chars)\n"
        "- 30%+ whitespace, high contrast, professional\n"
        "- Each bullet/item from PART 3 must appear as a distinct element\n"
        "- Do NOT render placeholder text like '{{anything}}' literally\n"
        "- Follow PART 1 LAYOUT strictly. The reference is for STYLE, not LAYOUT.\n"
        "\n"
        "▼ CRITICAL: HORIZONTAL ALIGNMENT (must follow) ▼\n"
        "- All main content (titles, lists, cards, badges) MUST be HORIZONTALLY CENTERED on the canvas.\n"
        "- Visual weight MUST be balanced left-right. NO left-heavy or right-heavy layouts.\n"
        "- Titles: centered at top (NOT left-aligned at top).\n"
        "- Vertical lists/steps: center each row's horizontal block; symmetric left/right margins.\n"
        "- DO NOT leave large empty margin on one side. Margins must be symmetric (left margin = right margin).\n"
        "- Decorative elements (sparkles, icons, etc.) MUST be symmetrically placed (e.g. both corners).\n"
        "- DO NOT add letterbox bars, black borders, or asymmetric padding.\n"
    )

    master_intro = (
        "Create a high-quality 16:9 presentation slide image (1920x1080).\n"
        "Follow the 4 PARTS below in order. PART 1 (LAYOUT) is the highest priority.\n\n"
    )

    return master_intro + layout_section + style_section + content_section + quality


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--content", type=str, help="スライド内容(単一・文字列)")
    parser.add_argument("--content-json", type=str, help="構造化コンテンツJSON文字列")
    parser.add_argument("--reference", type=str, required=True, help="参考画像パス")
    parser.add_argument("--layout", type=str, help="レイアウトID明示指定")
    parser.add_argument("--output", type=str, help="出力ファイル(単一)")
    parser.add_argument("--output-dir", type=str, help="出力ディレクトリ(複数)")
    parser.add_argument("--engine", choices=["auto", "chatgpt", "gemini", "openai"], default="auto")
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--candidates", type=int, default=1,
                        help="N回生成しベストを選択 (デフォルト1, 推奨3, 最大5, openaiエンジンのみ)")
    parser.add_argument("--project-name", type=str, default=None,
                        help="プロジェクト名 (出力サブフォルダ名に使われる)")
    args = parser.parse_args()

    # --output 未指定なら config から自動生成
    if not args.output:
        sys.path.insert(0, str(Path(__file__).parent))
        from config import make_project_dir
        project_dir = make_project_dir(args.project_name)
        args.output = str(project_dir / "slide.png")
        print(f"出力先 (自動): {args.output}")

    # 参考画像の品質チェック (警告のみ・処理は続行)
    ref_path_check = Path(args.reference)
    if ref_path_check.exists():
        validate_reference_image(ref_path_check)

    # スタイル抽出 (機械抽出)
    sys.path.insert(0, str(Path(__file__).parent))
    from extract_style import build_style_brief
    style_brief = build_style_brief(Path(args.reference))
    print(f"Style brief: {style_brief['prompt_hint'][:100]}...")

    # コンテンツ準備 (構造化 or 単純文字列)
    import json
    if args.content_json:
        content_dict = json.loads(args.content_json)
    else:
        content_dict = {"title": args.content or "Content"}

    # レイアウト選択
    if args.layout:
        layout_id = args.layout
    elif args.content or content_dict.get("title"):
        from pick_layouts import pick_layout_for_slide
        text = content_dict.get("title", "") + " " + content_dict.get("body", "")
        layout_id = pick_layout_for_slide(text or args.content, position=1, total=1)
    else:
        print("--content or --content-json or --layout required")
        sys.exit(1)

    print(f"Selected layout: {layout_id}")

    # レイアウト別コンテンツフィルタ
    # 各レイアウトが「描画していい/してはいけない」フィールドを制御し、
    # items リストが意図せず番号付きリストとして描画されるのを防ぐ。
    LAYOUT_CONTENT_FILTERS = {
        # 表紙/章扉: title + subtitle のみ
        "01-cover-title":        ["title", "subtitle", "presenter", "date"],
        "03-section-divider":    ["title", "subtitle", "part_number"],
        # 1メッセージ型: items を排除し title (+ subtitle に集約)
        "27-hero-statement":     ["title", "subtitle", "highlight_keyword", "label"],
        "29-warning-statement":  ["title", "warning_text", "subtitle"],
        # Q&A: items を排除、answer + supports (Claudeが前処理で変換)
        "28-qa-answer":          ["title", "answer", "supports"],
        # 横並びフロー: items を steps に絞る (3-4個)
        "17-process-flow":       ["title", "steps", "subtitle"],
        "19-step-horizontal":    ["title", "steps", "subtitle"],
        # 主+ボトムバナー: items + conclusion
        "30-content-with-banner": ["title", "items", "conclusion"],
        # 表紙バリエーション
        "31-illustrated-cover":  ["title", "subtitle", "hashtags", "accent_label"],
    }
    if layout_id in LAYOUT_CONTENT_FILTERS:
        allowed_keys = LAYOUT_CONTENT_FILTERS[layout_id]
        filtered_content = {
            k: v for k, v in content_dict.items()
            if k in allowed_keys and v
        }
        content_dict = filtered_content
        print(f"  Layout filter ({layout_id}): kept {list(content_dict.keys())}")

    # プロンプト合成
    layout_content = load_layout(layout_id)
    template = extract_prompt_template(layout_content)
    prompt = build_full_prompt(template, style_brief, content_dict)

    # エンジン実行
    engine = select_engine(args.engine)
    output_path = Path(args.output) if args.output else Path("output/slide.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ref_path = Path(args.reference)
    ok = False
    if engine == "chatgpt":
        ok = run_chatgpt(prompt, output_path, ref_path, args.timeout)
    elif engine == "gemini":
        ok = run_gemini(prompt, output_path, ref_path, args.timeout)
    elif engine == "openai":
        ok = run_openai(prompt, output_path, ref_path, args.timeout, args.candidates)

    if ok:
        print(f"\n[OK] Generated: {output_path}")
        return 0
    else:
        print(f"\n[NG] Generation failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
