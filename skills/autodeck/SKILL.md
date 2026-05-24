---
name: autodeck
description: |
  参考画像のスタイルでスライドを自動生成するスキル v2 (OpenAI API対応)。
  利用者は「スライド内容」と「参考画像」を渡すだけ。
  内容に応じて31種類のレイアウトから自動選択し、以下3エンジンから自動選択:
  - OpenAI API (gpt-image-1 = ChatGPT image 2.0): 最速・最安定 (推奨)
  - ChatGPT Web: Plus加入者向け
  - Gemini Web: 無料

  以下のキーワードで自動起動:
  - 「このスタイルでスライド作って」
  - 「○○枚のスライドを生成」
  - 「参考画像のような資料を作って」
  - 「インフォグラフィック作成」
  - 「ブログ画像作成」
  - 「OpenAI APIでスライド」「gpt-image-1で生成」
  - 「画像生成APIで資料」
tools: Read, Write, Edit, Glob, Grep, Bash
model: sonnet
allowed-tools:
  - Bash(python:*)
---

# autodeck — 参考画像スタイルでスライド自動生成

## 使い方 (利用者視点 — 2方式)

### 方式A: 対話的入力 (少数枚向け・最も簡単)

```
ユーザー: 「ref1.jpgのスタイルで3枚作って。
1枚目は表紙『AI副業の始め方』。
2枚目は3つの戦略：ターゲット選定、ツール活用、収益化。
3枚目はCTAで『今すぐ申込』」
↓
Claude が会話から構造化 → generate_deck.py 実行 → 完成
```

### 方式B: Excel貼付 (大量枚向け・効率的)

利用者が以下のような表をChatに貼付:

```
タイトル	内容	レイアウト
AI副業の始め方	月30万を目指すロードマップ	cover
本日のアジェンダ	①基礎 ②選び方 ③実践 ④まとめ	agenda
成功する3つの戦略	①ターゲット選定 ②ツール活用 ③収益化	cards-3col
Before/After	従来:手作業3時間 vs AI:30分	before-after
今すぐ無料相談	月30万を目指すあなたへ	cta-action
```

→ Claude が `content_parser.py` で構造化 → `generate_deck.py` で一括生成

**両方式とも参考画像1枚は必須。** タイトルだけでなく **内容も渡す**ことで品質UP。

## 内部処理フロー

```
[Step 0] 入力方式を判定
  - 自然言語 → Claudeが内容を構造化(対話的)
  - 表貼付  → content_parser.py で構造化

[Step 1] 各スライド要件抽出 (タイトル + 本文)
  - body_items: 箇条書きから個別項目を分解
  - layout_hint: 表のレイアウト列を尊重

[Step 2] レイアウト自動選択
  - layout_hint が明示されていればそれ優先
  - なければ pick_layouts.py で内容から推定

[Step 3] 参考画像から「スタイル」抽出
  - extract_style.py で主要色6色 + 役割推定
  - スタイルブリーフを生成

[Step 4] 各スライドのプロンプト合成
  - マスター + レイアウト型 + スタイル + コンテンツ
  - 一貫スタイル × 多様レイアウト

[Step 5] OpenAI API / ChatGPT / Gemini で順次生成
  - generate_deck.py が generate.py を順次呼出
  - エンジン自動選択: OpenAI APIキーあり → openai (推奨)
  - 各スライドをPNG保存

[Step 6] output/{project}/ に保存 + サマリー出力
```

## 利用者発話の解釈ルール

### 「3枚作って、1枚目は表紙〜」(対話的)
→ Claudeが要件を抽出してYAMLライクな構造に変換
→ 一時ファイル `output/_temp_content.json` に保存
→ `generate_deck.py --content-json` で実行

### Excel/表を貼付 (タブor縦棒区切り)
→ `content_parser.py` でJSON化
→ `generate_deck.py --content-file` で実行

### 1枚だけ作って欲しい場合
→ `generate.py` を直接呼出(従来通り)

## 18レイアウト

| カテゴリ | レイアウト |
|---------|----------|
| オープニング | 01.表紙 / 02.目次 / 03.章扉 |
| コンテンツ | 04.3カラム / 05.2x2 / 06.アイコンリスト / 07.ステップ / 08.テキスト+画像 / 09.引用 |
| 比較分析 | 10.Before/After / 11.メリデメ / 12.比較表 / 13.チェックリスト |
| データ数値 | 14.巨大数字 / 15.グラフ |
| 流れ時間 | 16.タイムライン / 17.プロセスフロー |
| クロージング | 18.CTA |

## レイアウト自動選択ルール

| 入力キーワード | 選択レイアウト |
|--------------|-------------|
| 表紙/タイトル | 01-cover-title (1枚目強制) |
| 目次/アジェンダ | 02-agenda-toc |
| 3つの〜 | 04-cards-3col |
| 4要素/2x2 | 05-cards-2x2 |
| ステップ/手順 | 07-step-numbered |
| Before/After/変化 | 10-before-after |
| メリット/デメリット | 11-pros-cons |
| 数字/売上/% | 14-big-number |
| グラフ/データ | 15-data-chart |
| ロードマップ/年表 | 16-timeline |
| 申込/締め | 18-cta-action (最終枚強制) |

## エンジン

| エンジン | モデル | 認証 | 速度 | 料金 | 制限 |
|---------|-------|-----|------|------|------|
| **openai** (推奨) | gpt-image-1 (=ChatGPT image 2.0) | APIキー | 速 (~45s/枚) | 1枚 $0.25 (high) | レート制限のみ |
| chatgpt | gpt-image-1 (Web版) | Cookie | 遅 (~60s/枚) | Plus $20/月 | 1日13-20枚 |
| gemini | nano-banana | Cookie | 遅 (~60s/枚) | 無料 | UI不安定 |

**自動選択** (`--engine auto`): OpenAI APIキーあり → openai / なければ Gemini認証 → gemini / どれもなければ chatgpt

### OpenAI API キー設定

```powershell
# 方式1: 環境変数 (推奨)
$env:OPENAI_API_KEY = "sk-..."

# 方式2: ファイル
# ~/.claude/skills/autodeck/data/openai_key.txt に sk-... を1行保存
```

API キー取得: https://platform.openai.com/api-keys (Tier 1以上が必要)

## 出力先設定 (v2.2)

生成スライドは **config.json の `output_root`** 配下に、プロジェクトごとのサブフォルダで自動整理されます。

### デフォルト
- Windows: `C:\autodeck\<timestamp>_<project_name>\`
- Mac/Linux: `~/autodeck/<timestamp>_<project_name>/`

### 設定変更

```bash
# 確認
python scripts/config.py --show

# 出力先変更
python scripts/config.py --set-output-root "D:/Documents/slides"

# デフォルトに戻す
python scripts/config.py --reset
```

### 生成時の動作

`--output` / `--output-dir` を未指定の場合:
- `output_root + タイムスタンプ + プロジェクト名` のフォルダが自動作成される
- 各スライド画像 + `deck_summary.json` がそこに保存される

例:
```
C:\autodeck\
├── 20260525_124530_AI副業ロードマップ\
│   ├── 01.png
│   ├── 02.png
│   ├── ...
│   └── deck_summary.json
└── 20260525_153012_営業資料\
    ├── ...
```

明示指定したい場合:
```bash
python scripts/generate_deck.py --output-dir /path/to/dir ...
```

## 参考画像の推奨条件 (v2.1 追加)

「左寄り問題」を避けるため、参考画像は以下の条件を満たすものを選んでください:

| 項目 | 推奨 | 影響 |
|------|------|------|
| アスペクト比 | 16:9 (1.6 - 2.0) | 構図ズレ防止 |
| 黒帯・UI要素 | なし (動画キャプチャ・スクショの周辺帯NG) | レターボックス再現防止 |
| コンテンツ位置 | 中央配置 | 左寄り再現防止 |
| 装飾配置 | 左右対称または分散 | 視覚重心の偏り防止 |

`scripts/validate_reference.py` が自動チェックし、警告を出力します:
```bash
python scripts/validate_reference.py <参考画像>
```

## ベスト選択モード (v2.1 追加)

同じプロンプトで N 回生成 → 最も中央寄せが取れた1枚を自動採用:
```bash
python scripts/generate.py --candidates 3 ...
```

- 1枚あたり N倍コスト・N倍時間 (N=3 なら約$0.75/枚・約2.5分)
- 中央寄せスコア (左右対称・重心・余白) で自動判定
- alt 候補は `*_cand1.png` `*_cand2.png` 等で保存され、手動選択も可能

## 統一エントリポイント

```bash
# 単一スライド
python scripts/generate.py \
    --content "AI副業の3つのコツ" \
    --reference samples/blue-info.jpg \
    --output output/slide.png

# 複数スライド (YAML)
python scripts/generate.py \
    --content-yaml deck.yaml \
    --reference samples/blue-info.jpg \
    --output-dir output/

# エンジン明示指定
python scripts/generate.py ... --engine openai|chatgpt|gemini|auto
```

## 利用者へのプロンプト指示

### ⚠️ 画像 Read ポリシー (必読・厳守) ⚠️

Claude が `Read` tool で画像を読み込むのは **デザイン参照画像 (`--reference` に渡す画像) のみ** に限定する。

| シーン | Read する? |
|------|----------|
| ユーザーが添付した参考画像 | ✅ **1回だけ** (確認 + 保全コピー直前) |
| 入力TSVだけ渡されたケース | ❌ 一切しない |
| `samples/` フォルダのサンプル画像群 | ❌ ファイル名一覧 + メタデータ取得で十分 |
| 過去に既に Read 済みの画像 | ❌ 会話履歴にある、再読み込み禁止 |
| 生成中・生成完了後の出力PNG | ❌ ユーザーが直接見るので自動Read不要 |
| 生成結果サマリーの確認 | ❌ `deck_summary.json` をテキストで読めば足りる |

**例外** (Read してよいケース):
- ユーザーが明示的に「○○.png を確認して」「左寄りかチェックして」と指示した場合
- メール添付・比較資料作成など、画像内容を扱う必要が明示された場合
- 生成失敗の原因調査をユーザーが依頼した場合

なぜこの制約か:
- 画像1枚で **数千トークン消費** = コンテキスト圧迫
- 参考画像のスタイル分析は `extract_style.py` が自動実行
- 参考画像の品質チェックは `validate_reference.py` が自動実行
- ベスト選定は `select_best.py` が自動実行
- → Claude が肉眼で見る必要は**ない**

### 通常フロー (利用者がチャットに画像を添付した場合) ★標準★

利用者は **画像を添付 + スライド内容を文章で書く** だけ。ファイルパスは指定不要。

Claude (Code) が裏で行う手順:

1. **添付画像のファイルパスを取得**
   - Claude Code は添付されたファイルへのパスを Claude に渡す
   - そのパスを `Read` で確認 (壊れていないか)

2. **永続化された場所にコピー**
   - 添付ファイルは temp 領域にあり後で消える可能性があるため、必ず保全
   - コピー先: `~/.claude/skills/autodeck/samples/user/_chat_<timestamp>.png`
   - bash 例:
     ```bash
     mkdir -p ~/.claude/skills/autodeck/samples/user
     cp "<添付画像の元パス>" ~/.claude/skills/autodeck/samples/user/_chat_$(date +%Y%m%d_%H%M%S).png
     ```

3. **スライド内容を確認** (複数枚なら個々のタイトル)

4. **`generate.py --reference <コピー先のパス>` で実行**
   - レイアウト自動選択
   - スタイル抽出
   - 中央寄せ強制プロンプト合成
   - OpenAI API で生成

5. **`output/{project}/` に保存して結果報告**

### 利用者がファイルパスを指定した場合

ファイルパスをそのまま `--reference` に渡す (従来通り)。

### TSV/Excel を貼ったら ★最重要・必読★

**Claude (Code) は生成前に、必ず以下を実行する:**

#### Step 1: TSV の各行を意味的に読む
タイトルと内容を見て、そのスライドが「本質的にどんな構造なのか」を判断する。
箇条書き記号 (①②③) が含まれていても、それは **書き方** であって **構造** ではない。

#### Step 2: 31レイアウトから最適なものを選定

判定基準 (主要パターン):

| スライドの本質 | 推奨レイアウト |
|--------------|--------------|
| 結論メッセージを大きく伝える | 27-hero-statement |
| 警告・NG・避けたいこと | 29-warning-statement |
| ランキング・順位 | 19-step-horizontal |
| 時系列・日数・ロードマップ | 16-timeline |
| 工程・成長段階 (矢印フロー) | 17-process-flow |
| まとめ・ゴール+結論 | 30-content-with-banner |
| 行動喚起・今日からやること | 18-cta-action |
| 確認事項・タスクリスト | 13-checklist |
| 3つの要素・サービス紹介 | 04-cards-3col |
| 比較 (2軸) | 10-before-after / 11-pros-cons |
| Q&A・答え発表 | 28-qa-answer |
| 4つの要素・象限 | 05-cards-2x2 |
| 5項目以上の汎用リスト | 06-icon-list |
| プロセス手順 (1〜N) | 07-step-numbered |
| 自己紹介・プロフィール | 22-profile-bio |
| 質問・ワーク・内省 | 23-question-prompt |

#### Step 3: 多様化チェック (連続回避)

**同じレイアウトが3枚以上連続しない**ように調整する。  
全体で同じレイアウトの占有率が **40% 以上にならない**ようにバランスをとる。

#### Step 4: TSV の「レイアウト」列を Claude が自動で埋める/上書き

ユーザーから渡された TSV にレイアウト列が空、または明らかに偏っている場合は、
Step 1-3 で判定したレイアウトIDを Claude が記入してから `generate_deck.py --content-file` に渡す。

#### Step 4.5: ★items を「レイアウト固有の構造」に変換★

レイアウトを割り当てたら、Claude は items を **そのレイアウト用の意味的フィールドに変換** する。
items をそのまま渡すと AI が「番号付きリスト」と判断して全て縦リストになるため。

| レイアウト | 変換ルール |
|----------|----------|
| 27-hero-statement | items を読んで核心メッセージを抽出 → `title` か `subtitle` に1文で集約。items は渡さない |
| 28-qa-answer | 最重要1項目を `answer` に。残り3つを `supports` (3バッジ) に短縮 |
| 29-warning-statement | items を統合した警告文1つを `warning_text` に集約。items は渡さない |
| 17-process-flow | items を 3-5個の `steps` (各 1-2語) に圧縮。横並び矢印用 |
| 19-step-horizontal | items を `steps` (各 1-2語) に短縮 |
| 30-content-with-banner | items はそのまま、+ `conclusion` バナー文を追加 |
| 01-cover-title / 03-section-divider | items は捨てる。title + subtitle のみ |
| その他 (cards/checklist/icon-list) | items そのまま渡してOK |

#### Step 5: 生成開始前にユーザーに割り当てを提示

```
[16枚デッキ予定]
01: 01-cover-title       (表紙)
02: 13-checklist          (確認事項)
03: 29-warning-statement (リスク警告)
04: 06-icon-list         (考え方)
...

これで進めてよろしいですか?
```

> 注: `pick_layouts.py` は **フォールバック**であって、第一義は Claude の意味的判定。
> 箇条書き記号(①②③)だけで全部 step-numbered になる事態は避けること。

### 内部処理ステップ

1. 参考画像取得 (添付 or パス)
2. スライド内容確認
3. `validate_reference.py` で参考画像品質チェック (警告出力)
4. `pick_layouts.py` で内容→レイアウト自動選択
5. `extract_style.py` で参考画像→スタイル抽出
6. `generate.py` で各スライドを順次生成
7. `output/` に保存して結果報告

## 環境セットアップ (初回のみ)

### ChatGPT 認証
```bash
cd C:/programing/.claude/skills/chatgpt-image2
python scripts/run.py auth_manager.py setup
```

### Gemini 認証
```bash
python scripts/gemini_browser.py --auth-setup
```

## 制約事項

- 出力は PNG 画像のみ（編集不可）
- 1スライドあたり 約60秒
- 連続生成は ChatGPT のレート制限に注意
- 日本語フォントは Noto Sans JP を推奨
