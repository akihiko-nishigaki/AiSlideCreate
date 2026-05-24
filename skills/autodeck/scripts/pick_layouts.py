#!/usr/bin/env python3
"""
内容からレイアウトを自動選択

使い方:
    python pick_layouts.py --content content.yaml
    python pick_layouts.py --topic "AI副業" --slide-titles "intro,risks,steps,closing"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


# キーワード → レイアウトID マッピング
# 注: ①②③のような汎用箇条書き記号は使わない (使うと全スライドが step-numbered に偏る)
LAYOUT_KEYWORDS = {
    "01-cover-title": ["表紙", "タイトル", "カバー", "冒頭", "オープニング", "intro"],
    "02-agenda-toc": ["目次", "アジェンダ", "全体像", "概要", "agenda", "contents"],
    "03-section-divider": ["章", "セクション", "part", "chapter", "第"],
    "04-cards-3col": ["3つの", "三つ", "三大", "3カラム", "3つのポイント", "メニュー", "サービス", "商品化"],
    "05-cards-2x2": ["4つの", "4要素", "2x2", "4象限", "quadrant"],
    "06-icon-list": ["リスト", "一覧", "ポイント", "項目", "特徴", "考え方", "判断基準"],
    "07-step-numbered": ["ステップ", "手順", "step", "方法", "コツ", "順番", "やり方", "プロセス"],
    "08-text-with-image": ["解説", "図解", "説明"],
    "09-quote-emphasis": ["引用", "名言", "お客様の声", "quote", "testimonial", "証言"],
    "10-before-after": ["before", "after", "前後", "ビフォーアフター", "変化前", "vs"],
    "11-pros-cons": ["メリット", "デメリット", "長所", "短所", "pros", "cons"],
    "12-comparison-table": ["比較", "表", "table", "一覧表"],
    "13-checklist": ["チェックリスト", "確認", "todo", "必須", "確認すべき", "確認する", "管理", "守る", "残す"],
    "14-big-number": ["数字", "売上", "mau", "億", "%", "kpi", "実績", "万円"],
    "15-data-chart": ["グラフ", "chart", "推移", "データ", "統計", "分析"],
    "16-timeline": ["タイムライン", "年表", "歴史", "ロードマップ", "進化", "日目", "30日", "60日", "週目", "月目", "スケジュール"],
    "17-process-flow": ["フロー", "流れ", "アーキテクチャ", "仕組み", "連携", "workflow", "成長ステップ"],
    "18-cta-action": ["申込", "登録", "今すぐ", "行動", "cta", "締め", "closing", "今日からやること", "今日から", "行動喚起", "やること"],
    "19-step-horizontal": ["横並び", "横ステップ", "ランキング", "ranking", "step-horizontal", "おすすめ順", "順位"],
    "20-icon-row-4": ["4アイコン", "アイコン並列", "icon-row", "4キーワード"],
    "21-badge-grid": ["バッジ", "タグ", "属性", "ng項目", "キーワード集", "badge"],
    "22-profile-bio": ["プロフィール", "講師紹介", "著者紹介", "自己紹介", "profile", "経歴", "about me"],
    "23-question-prompt": ["問い", "質問", "ワーク", "考えてみる", "想像してみる", "内省", "reflection", "exercise"],
    "24-pricing-offer": ["価格", "料金", "プラン", "オファー", "特別価格", "値引き", "限定", "pricing", "offer"],
    "25-testimonial-multi": ["複数の声", "受講生の声", "推薦", "実績紹介", "testimonials", "reviews"],
    "26-photo-with-overlay": ["背景写真", "ビジュアル重視", "写真背景", "ヒーロー画像", "全面写真", "hero-image"],
    "27-hero-statement": ["核心", "主張", "大事なのは", "結論は", "これが", "hero", "statement", "大切なのは", "答えは", "正解", "が大事"],
    "28-qa-answer": ["共通点", "答え", "回答", "answer", "q&a", "faq", "解決策", "結論バッジ", "ズバリ"],
    "29-warning-statement": ["注意", "警告", "ng", "ダメ", "落とし穴", "失敗", "危険", "よくある間違い", "warning", "alert", "避けたい", "避ける", "リスク"],
    "30-content-with-banner": ["ポイント+結論", "まとめバナー", "結論バナー", "要点+まとめ", "takeaway", "ボトムバナー", "ゴールは", "まとめ", "総まとめ"],
    "31-illustrated-cover": ["イラスト表紙", "キャラ装飾", "sns表紙", "漫画タイトル", "illustrated", "hashtag-cover", "ハッシュタグ"],
}


def score_layouts(text: str) -> dict:
    """文字列からレイアウトIDごとのスコアを計算"""
    text_lower = text.lower()
    scores = {}
    for layout_id, keywords in LAYOUT_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if kw.lower() in text_lower:
                score += 10
        scores[layout_id] = score
    return scores


def pick_layout_for_slide(slide_text: str, position: int, total: int) -> str:
    """1スライド分のテキストから最適レイアウトを選択"""
    # ルール1: 1枚目は cover (位置優先)
    if position == 1:
        return "01-cover-title"
    # ルール2: 最後は cta
    if position == total:
        return "18-cta-action"
    # ルール3: 2枚目で目次キーワードがあれば agenda
    scores = score_layouts(slide_text)
    if position == 2 and scores.get("02-agenda-toc", 0) > 0:
        return "02-agenda-toc"

    # それ以外はスコア最高のレイアウト
    best = max(scores.items(), key=lambda kv: kv[1])
    if best[1] > 0:
        return best[0]
    # マッチなければ汎用カードグリッド
    return "06-icon-list"


def plan_deck(slide_texts: list[str]) -> list[dict]:
    """複数スライドのデッキ計画を生成"""
    total = len(slide_texts)
    plan = []
    used_purposes = []
    for i, text in enumerate(slide_texts, 1):
        layout = pick_layout_for_slide(text, i, total)
        # 多様性: 同じレイアウトを3連続させない
        if len(used_purposes) >= 2 and used_purposes[-1] == layout and used_purposes[-2] == layout:
            # 2番目に高いスコアを取る
            scores = score_layouts(text)
            sorted_layouts = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
            for alt, score in sorted_layouts:
                if alt != layout:
                    layout = alt
                    break
        plan.append({"position": i, "layout": layout, "content_preview": text[:50]})
        used_purposes.append(layout)
    return plan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slide-titles", type=str, help="カンマ区切りのスライドタイトル群")
    parser.add_argument("--content", type=str, help="YAMLファイルパス")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.content:
        try:
            import yaml
        except ImportError:
            print("pip install pyyaml")
            sys.exit(1)
        with open(args.content, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        slide_texts = [s.get("title", "") + " " + s.get("body", "") for s in data.get("slides", [])]
    elif args.slide_titles:
        slide_texts = [t.strip() for t in args.slide_titles.split(",")]
    else:
        print("--content or --slide-titles required")
        sys.exit(1)

    plan = plan_deck(slide_texts)

    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        print(f"=== Deck Plan ({len(plan)} slides) ===")
        for p in plan:
            print(f"  {p['position']:2d}. [{p['layout']}] {p['content_preview']}")


if __name__ == "__main__":
    main()
