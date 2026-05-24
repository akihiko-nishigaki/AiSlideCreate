#!/usr/bin/env bash
# autodeck Bundle セットアップスクリプト (Mac/Linux)
# 使い方: bash INSTALL.sh

set -e

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILLS_ROOT="$HOME/.claude/skills"

echo ""
echo "=== autodeck Bundle Setup ==="
echo ""

# 0. 事前チェック
echo "[0/6] 事前チェック..."

# 0a. Chrome 存在確認
CHROME_FOUND=0
for p in \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    "/usr/bin/google-chrome" \
    "/usr/bin/google-chrome-stable" \
    "/snap/bin/google-chrome"; do
    if [ -e "$p" ]; then CHROME_FOUND=1; break; fi
done
if command -v google-chrome &>/dev/null || command -v chromium &>/dev/null; then
    CHROME_FOUND=1
fi
if [ "$CHROME_FOUND" -eq 0 ]; then
    echo "  Google Chrome が見つかりません"
    echo "  https://www.google.com/chrome/ からインストールしてください"
    exit 1
fi
echo "  OK Google Chrome 検出"

# 0b. Claude Code 確認
if ! command -v claude &>/dev/null; then
    echo "  Claude Code (claude コマンド) が見つかりません"
    echo "  https://claude.com/claude-code からインストールしてください"
    echo "  (スキル配置のみ続行する場合は Enter、中止は Ctrl+C)"
    read -r
else
    echo "  OK Claude Code 検出"
fi

# 1. Python 確認
echo ""
echo "[1/6] Python 確認..."
if ! command -v python3 &>/dev/null; then
    echo "  python3 が見つかりません。3.10+ をインストールしてください"
    exit 1
fi
PY_VER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PY_MAJOR=$(echo "$PY_VER" | cut -d. -f1)
PY_MINOR=$(echo "$PY_VER" | cut -d. -f2)
if [ "$PY_MAJOR" -lt 3 ] || { [ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 10 ]; }; then
    echo "  Python 3.10 以上が必要です (現在: $PY_VER)"
    exit 1
fi
echo "  OK $(python3 --version)"

# 2. 依存パッケージ
echo ""
echo "[2/6] 依存パッケージインストール..."
python3 -m pip install --upgrade pip --quiet
python3 -m pip install pillow pyyaml patchright openai --quiet
echo "  OK pillow / pyyaml / patchright / openai"

# 3. Playwright Chromium
echo ""
echo "[3/6] Playwright Chromium セットアップ..."
python3 -m patchright install chromium >/dev/null 2>&1
echo "  OK Chromium"

# 4. スキル配置
echo ""
echo "[4/6] スキル配置..."
mkdir -p "$SKILLS_ROOT"

for skill in autodeck chatgpt-image2; do
    DEST="$SKILLS_ROOT/$skill"
    SRC="$SRC_DIR/skills/$skill"

    if [ ! -d "$SRC" ]; then
        echo "  $skill ソースなし、スキップ: $SRC"
        continue
    fi

    if [ -d "$DEST" ]; then
        read -p "  $skill 既存、上書きしますか? (Y/N): " reply
        if [ "$reply" != "Y" ] && [ "$reply" != "y" ]; then
            echo "  $skill スキップ"
            continue
        fi
        rm -rf "$DEST"
    fi

    mkdir -p "$DEST"
    rsync -a --exclude='__pycache__' --exclude='data' --exclude='output' --exclude='.venv' "$SRC/" "$DEST/"
    echo "  OK $skill -> $DEST"
done

# 5. パス参照修正
echo ""
echo "[5/6] パス参照を調整..."
NEW_PATH="$SKILLS_ROOT/chatgpt-image2"

for f in "$SKILLS_ROOT/autodeck/scripts/generate.py" "$SKILLS_ROOT/autodeck/scripts/gemini_browser.py"; do
    if [ -f "$f" ]; then
        sed -i.bak "s|Path(\"C:/programing/.claude/skills/chatgpt-image2\")|Path(\"$NEW_PATH\")|g" "$f"
        rm -f "$f.bak"
        echo "  OK $(basename "$f") パス更新"
    fi
done

# 6. 出力先フォルダ設定
echo ""
echo "[6/6] 出力先フォルダ設定..."
DEFAULT_OUTPUT_ROOT="$HOME/autodeck"
read -p "  生成スライドの保存先 (Enterでデフォルト: $DEFAULT_OUTPUT_ROOT): " OUTPUT_INPUT
if [ -z "$OUTPUT_INPUT" ]; then
    OUTPUT_ROOT="$DEFAULT_OUTPUT_ROOT"
else
    OUTPUT_ROOT="$OUTPUT_INPUT"
fi

mkdir -p "$OUTPUT_ROOT"
echo "  OK 出力先: $OUTPUT_ROOT"

CONFIG_DIR="$SKILLS_ROOT/autodeck/data"
CONFIG_PATH="$CONFIG_DIR/config.json"
mkdir -p "$CONFIG_DIR"

cat > "$CONFIG_PATH" <<EOF
{
  "output_root": "$OUTPUT_ROOT",
  "project_subdir_format": "{ts}_{name}",
  "default_engine": "auto",
  "default_quality": "high"
}
EOF
echo "  OK config.json 保存: $CONFIG_PATH"

echo ""
echo "=== セットアップ完了 ==="
echo ""
echo "次のステップ (以下のいずれかを選択):"
echo ""
echo "  【方法A: OpenAI API (推奨・最速・最安定)】"
echo "     1. https://platform.openai.com/api-keys でキー取得 (Tier1以上)"
echo "     2. 環境変数を設定 (.bashrc / .zshrc に追記):"
echo "        export OPENAI_API_KEY=\"sk-...\""
echo ""
echo "  【方法B: ChatGPT Web (Plus月額 / 1日制限あり)】"
echo "     cd \"$SKILLS_ROOT/chatgpt-image2\""
echo "     python3 scripts/run.py auth_manager.py setup"
echo ""
echo "  【方法C: Gemini (無料・UI不安定)】"
echo "     cd \"$SKILLS_ROOT/autodeck\""
echo "     python3 scripts/gemini_browser.py --auth-setup"
echo ""
echo "  Claude Code で起動:"
echo "     『このスタイルでスライド作って』+ 画像添付 + 内容指定"
echo ""
