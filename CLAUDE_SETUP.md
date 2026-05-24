# Claude Code に丸投げセットアップ

INSTALL スクリプトを手で叩く代わりに、Claude Code に以下を依頼すれば全部やってくれます。

## 使い方

1. **Claude Code は事前にインストールしておく必要があります** (これだけは手動)
   - Windows: https://claude.com/claude-code
   - インストール後 PowerShell で `claude --version` が動けばOK

2. このバンドルフォルダを任意の場所に展開
   - 例: `C:\autodeck-bundle\`

3. Claude Code を起動
   ```powershell
   cd C:\autodeck-bundle
   claude
   ```

4. 下記プロンプトをそのままコピペして送信

---

## Claude Code 依頼プロンプト (コピペ用)

```
このフォルダは autodeck Bundle というスライド自動生成スキルセットの配布パッケージです。
README.md と INSTALL.ps1 (Windows) / INSTALL.sh (Mac/Linux) を読み、
私のPCで使えるように一連のセットアップを実行してください。

具体的には以下を順番に進めてください:

1. 現環境の確認:
   - OS判定 (Windows / Mac / Linux)
   - Python 3.10+ がインストール済みか
   - Google Chrome がインストール済みか
   - PowerShell ExecutionPolicy (Windowsのみ)

2. 不足しているものを自動インストール:
   - Windows なら winget で Python と Chrome を入れて
     (winget install Python.Python.3.11 / winget install Google.Chrome)
   - Mac なら brew で
     (brew install python@3.11 / brew install --cask google-chrome)
   - PowerShell ExecutionPolicy が Restricted なら
     Set-ExecutionPolicy -Scope CurrentUser RemoteSigned を私の承認後に実行

3. 依存パッケージインストール:
   - pip install pillow pyyaml patchright openai
   - python -m patchright install chromium

4. スキル配置:
   - skills/autodeck/ を ~/.claude/skills/autodeck/ にコピー
   - skills/chatgpt-image2/ を ~/.claude/skills/chatgpt-image2/ にコピー
   - data/ output/ __pycache__ .venv はコピー対象外
   - autodeck/scripts/generate.py と gemini_browser.py 内の
     "C:/programing/.claude/skills/chatgpt-image2" を新パスに書換

5. 動作確認:
   - python ~/.claude/skills/autodeck/scripts/generate.py --help が動くか確認
   - ChatGPT認証はまだ実行しなくてよい(後で私が実行)

6. 完了報告:
   - 何をインストールしたか
   - 配置先パス
   - 次に私がやるべきこと(ChatGPT認証手順)
   を明示して終了

途中で私の承認が必要なステップ(Chocolatey/winget/brewでのソフトインストール、
ExecutionPolicy 変更など)は、必ず私に確認してから進めてください。
```

---

## Claude Code が自動でできること

- Python pip install (pillow / pyyaml / patchright)
- Playwright Chromium 取得
- スキルファイルの配置 (`~/.claude/skills/` 配下)
- generate.py のパス書換 (元PC依存パスを新PCに合わせる)
- 動作確認 (`--help` 実行)
- winget (Windows) / brew (Mac) でのPython・Chrome導入 (※ユーザー承認後)

## Claude Code が自動でできないこと

| 項目 | 理由 |
|------|------|
| Claude Code 自体のインストール | 鶏卵問題 (これがないとプロンプトが渡せない) |
| ChatGPT/Google アカウントへの実ログイン | 認証情報・2FAは人間が入力する必要あり |
| 有料プラン契約 | クレジットカード入力が必要 |

## 生成エンジン設定 (セットアップ完了後)

以下のいずれか1つを設定すればすぐ使えます。

### 推奨: OpenAI API (最速・最安定)

```
OpenAI API キーを設定してください。私のキーは sk-... です。
PowerShell の環境変数 OPENAI_API_KEY に永続設定をお願いします。
([Environment]::SetEnvironmentVariable で User スコープ)
```

API キー取得: https://platform.openai.com/api-keys (Tier1以上)

### 代替: ChatGPT Web (Plusアカウント)

```
ChatGPT認証を実行してください。
~/.claude/skills/chatgpt-image2 配下で
python scripts/run.py auth_manager.py setup
を実行し、ブラウザが開いたら私が手動でログインします。
```

### 代替: Gemini (無料・UI不安定)

```
Gemini認証を実行してください。
~/.claude/skills/autodeck/scripts/gemini_browser.py --auth-setup
を実行します。
```

## トラブル時

セットアップ中にエラーが出たら、そのエラーメッセージをそのまま Claude Code に貼って:
```
このエラーが出ました。原因と対処を教えて、可能なら直してください。
[エラーメッセージをここに貼付]
```

で大体は解決します。
