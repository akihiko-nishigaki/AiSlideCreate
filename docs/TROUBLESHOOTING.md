# Troubleshooting

## インストール時

### `python` コマンドが見つからない
- Windowsで `python` を実行すると Microsoft Store が開く場合: コマンドプロンプトで `where python` を実行し、実体パスを確認。Pythonインストール時に「Add to PATH」を有効化して再インストール推奨。
- Mac/Linux: `python3` を使用。`python` のシンボリックリンクが必要なら `ln -s $(which python3) /usr/local/bin/python`。

### `patchright install chromium` が失敗
- ネットワーク制限環境下では失敗することあり。手動で:
  ```
  python -m patchright install chromium --force
  ```
- それでも失敗する場合: 通常の `playwright install chromium` でも代用可能。

### スキル配置先が見つからない
- `~/.claude/skills/` が存在しない場合は手動作成:
  ```
  mkdir -p ~/.claude/skills
  ```

## 認証時

### ChatGPT auth_manager.py setup でログインできない
- 2FA設定済アカウントは、必ずTOTPコードを入力。Authenticator自動補完は非対応。
- Cloudflare CAPTCHA が出る場合: 手動でクリア。完了後、ターミナルでEnter押下。
- セッション保存先: `chatgpt-image2/data/chrome_profile/` 配下に Cookie が保存される。

### Gemini auth_setup が「ログイン済み」と誤判定する
**既知の不具合** (現スクリプトの検出ロジックが未ログイン紹介ページも検出してしまう)。

対処:
1. `--show-browser` 付きで実行し、画面右上に「ログイン」ボタンが残っていないか目視確認
2. 残っていれば手動でログイン完了させてから300秒以内にチャット画面まで到達
3. または `gemini_browser.py` の `auth_setup()` 内で「ログイン」ボタン非表示を検出条件に追加してパッチ

検出条件改善案 (将来パッチ用):
```python
# 「ログイン」ボタンが見えない = ログイン済み
login_btn = page.locator('button:has-text("ログイン"), a:has-text("ログイン")')
if login_btn.count() == 0 or not login_btn.first.is_visible():
    # logged in
```

### Gemini UI が変わって「画像を作成」が見つからない
2026年初頭にGemini UIが大幅変更。「ツール → 画像を作成」サブメニューが廃止された可能性あり。
- 暫定: プロンプトに直接「画像で出力してください」「画像生成モードで」と明記し、Geminiの自動判定に任せる
- 根本対応: `gemini_browser.py` の `_find_image_create_option()` を新UIに合わせて更新する必要あり

## 生成時

### ChatGPT で 「You've hit the plus plan limit」
- Plusプランは1日あたりの画像生成枚数に上限あり (おおむね約13〜20枚で制限)
- メッセージ内に表示される cooldown 時間 (例: 7時間41分) 経過後に再開
- 大量生成が必要なら ChatGPT Pro / Team プランの検討、または Gemini への切替

### 生成画像が縦長/横長になる
- プロンプト内の `16:9 aspect ratio (1920x1080)` を強調
- 生成エンジンは比率指定を「ヒント」として扱うため100%保証されない
- 必要なら出力後にPILでリサイズ:
  ```python
  from PIL import Image
  img = Image.open("slide.png").resize((1920, 1080), Image.LANCZOS)
  img.save("slide_1920x1080.png")
  ```

### スライドのテキストが文字化け
- 日本語フォントが利用できない場合に発生
- プロンプトに `Use Noto Sans JP font for Japanese text. Do NOT garble Japanese characters.` を明記
- それでも頻発する場合は生成エンジンの限界。再生成で改善する場合あり

### 同じレイアウトばかり生成される (多様性低下)
- `pick_layouts.py` でレイアウト自動選択を有効化(コンテンツ内容に応じてレイアウトID変動)
- TSV/Excel入力時は「レイアウト」列を明示指定すると確実
- 26レイアウトの一覧は `autodeck/layouts/` 参照

## 配置・運用

### 別PC移行時に元PCの認証セッションを引き継ぎたい
- ChatGPT: `chatgpt-image2/data/chrome_profile/` をコピー (※デバイス指紋が変わるため再ログイン要求される可能性あり)
- Gemini: `autodeck/data/gemini_profile/` をコピー
- どちらも完全保証されないため、新PCで再認証する前提が無難

### スキル一覧に表示されない
- Claude Code を再起動
- `~/.claude/skills/<skill_name>/SKILL.md` が存在するか確認
- SKILL.md の先頭YAMLフロントマターが正しいか確認
