---
name: chatgpt-image2
description: ChatGPT Web版(Image生成)をPlaywrightで自動操作する画像生成スキル
allowed-tools: Read, Write, Edit, Bash, Grep, Glob
---

# ChatGPT Image2 Generator

ChatGPT Web版（chatgpt.com）の画像生成機能をPlaywrightで自動操作するスキル。
nanobanana-pro と同じ構成（patchright + persistent context）で動作する。

## When to Use This Skill

- 「ChatGPTで画像を生成して」
- 「GPT Imageで画像作って」
- 「ChatGPTのImage2で〜の画像を作って」
- ChatGPT Plusアカウントで生成した画像が必要なとき

**他選択肢:**
- Gemini NanoBanana → `nanobanana-pro`
- OpenAI APIで安定生成したい → 別途 API スキルを使用

## Quick Start

```bash
cd C:/programing/.claude/skills/chatgpt-image2

# 1. 認証状態確認
python scripts/run.py auth_manager.py status

# 2. 認証セットアップ（初回のみ。ブラウザが開く）
python scripts/run.py auth_manager.py setup

# 3. 画像生成
python scripts/run.py image_generator.py \
  --prompt "夕焼けの山々、水彩画風" \
  --output output/sunset.png

# 4. ブラウザを表示してデバッグ
python scripts/run.py image_generator.py \
  --prompt "猫" \
  --show-browser
```

## How It Works

1. `chatgpt.com` を開く（permanent profile使用）
2. 新規チャットを開始
3. プロンプトを入力（"画像を生成: ..." 形式）
4. 送信し画像生成完了を待つ
5. 生成画像を抽出してダウンロード

```
┌──────────────┐    ┌───────────────┐    ┌──────────────┐
│ Prompt入力   │ →  │ ChatGPT生成   │ →  │ 画像取得保存 │
└──────────────┘    └───────────────┘    └──────────────┘
```

## Parameters

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `--prompt` | Yes | - | 画像生成プロンプト |
| `--output` | No | `output/generated_image.png` | 出力先 |
| `--show-browser` | No | False | ブラウザを表示（デバッグ用）|
| `--timeout` | No | 240 | 最大待機秒数 |
| `--model` | No | auto | `gpt-4o`, `gpt-5` 等を指定可能 |

## Authentication

ChatGPTは Cloudflare ボット検知 + OAuth セッションで保護されているため、
初回は手動でログインが必要です。

```bash
# 初回認証（ブラウザが開く → ログイン → 自動検出）
python scripts/run.py auth_manager.py setup

# 状態確認
python scripts/run.py auth_manager.py status

# クリア（再ログインしたい時）
python scripts/run.py auth_manager.py clear
```

セッション cookie (`__Secure-next-auth.session-token` 等) は
`data/state.json` に永続化されます。寿命は約 30 日。

## Architecture

```
chatgpt-image2/
├── SKILL.md              # このファイル
├── requirements.txt      # patchright 依存
├── scripts/
│   ├── run.py            # venv ラッパー
│   ├── config.py         # URL/タイムアウト設定
│   ├── browser_utils.py  # 永続コンテキスト + StealthUtils
│   ├── auth_manager.py   # ログイン管理
│   └── image_generator.py # 画像生成本体
├── data/
│   ├── browser_profile/  # Chromeプロファイル
│   └── state.json        # cookie保存
└── output/               # 生成画像
```

## Troubleshooting

| 症状 | 対処 |
|------|------|
| Cloudflare チャレンジ | `--show-browser` で手動通過 |
| 認証切れ | `auth_manager.py setup` を再実行 |
| UIセレクタが見つからない | `--show-browser` でDOM確認 |
| 生成拒否 | プロンプトを変更（ポリシー違反回避）|
| タイムアウト | `--timeout 360` |

## Notes

- **初回起動はやや遅い**（ブラウザ起動 + Cloudflare 通過）
- **2回目以降は速い**（プロファイル再利用）
- **無料アカウントは生成回数制限あり**（Plus/Pro推奨）
- **UIセレクタは ChatGPT 更新で破損する可能性あり**
