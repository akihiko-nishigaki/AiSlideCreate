# Quick Start

## インストール

```powershell
# ZIPを展開後、autodeck/ に入って:
.\INSTALL.ps1
```

## 初回認証 (1回のみ)

### ChatGPT
```powershell
cd C:\programing\.claude\skills\chatgpt-image2
python scripts\run.py auth_manager.py setup
# → ブラウザが開く → ChatGPTにログイン
```

### Gemini (オプション)
```powershell
python ~\.claude\skills\autodeck\scripts\gemini_browser.py --auth-setup
# → ブラウザが開く → Googleアカウントでログイン
```

## 使い方 (Claude Code 内)

### 例1: 単一スライド
```
ユーザー: 「これ作って」
        + 参考画像 (添付)
        + 内容「AI副業の3つのコツを紹介」
```

### 例2: 複数スライド
```
ユーザー: 「以下16枚を作って」
        + 参考画像
        + 各スライドのタイトル一覧
```

### 例3: CLI 直接実行
```bash
python scripts/generate.py \
    --content "AI副業の3つのコツ" \
    --reference samples/blue-info.jpg \
    --output output/slide.png \
    --engine auto
```

## トラブルシューティング

| 問題 | 対処 |
|------|------|
| ChatGPT認証エラー | `auth_manager.py setup` 再実行 |
| Gemini認証エラー | `--auth-setup` 実行 |
| タイムアウト | `--timeout 360` |
| 日本語が歪む | 参考画像のフォント情報を改善 |
| 連続失敗 | ChatGPTレート制限の可能性、1-2時間待機 |
