# autodeck セットアップスクリプト (Windows)
# 使い方: .\INSTALL.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== autodeck Setup ===" -ForegroundColor Cyan
Write-Host ""

# 1. Python 確認
Write-Host "[1/4] Python 確認..."
$pythonVer = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Python が見つかりません" -ForegroundColor Red
    Write-Host "  https://www.python.org/ からインストールしてください"
    exit 1
}
Write-Host "  ✓ $pythonVer" -ForegroundColor Green

# 2. 必要なパッケージ
Write-Host ""
Write-Host "[2/4] 依存パッケージインストール..."
python -m pip install pillow pyyaml --quiet 2>&1 | Out-Null
Write-Host "  ✓ pillow, pyyaml" -ForegroundColor Green

# 3. chatgpt-image2 スキル存在確認
Write-Host ""
Write-Host "[3/4] ChatGPT-image2 スキル確認..."
$chatgptSkill = "C:\programing\.claude\skills\chatgpt-image2"
if (Test-Path $chatgptSkill) {
    Write-Host "  ✓ chatgpt-image2 スキル発見: $chatgptSkill" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  chatgpt-image2 スキルが見つかりません" -ForegroundColor Yellow
    Write-Host "  ChatGPT エンジン利用には別途インストールが必要"
}

# 4. インストール先確認
Write-Host ""
Write-Host "[4/4] スキル配置..."
$skillDest = "$env:USERPROFILE\.claude\skills\autodeck"
$srcDir = $PSScriptRoot

if (Test-Path $skillDest) {
    Write-Host "  既存の autodeck を上書きしますか? (Y/N)" -ForegroundColor Yellow
    $reply = Read-Host
    if ($reply -ne "Y" -and $reply -ne "y") {
        Write-Host "  中止しました"
        exit 0
    }
    Remove-Item -Recurse -Force $skillDest
}

New-Item -ItemType Directory -Force -Path $skillDest | Out-Null
Copy-Item -Recurse -Path "$srcDir\*" -Destination $skillDest -Exclude @("INSTALL.ps1", ".git", "output", "__pycache__")
Write-Host "  ✓ 配置先: $skillDest" -ForegroundColor Green

# 完了
Write-Host ""
Write-Host "=== セットアップ完了 ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "次のステップ:"
Write-Host "  1. ChatGPT 認証:"
Write-Host "     cd C:\programing\.claude\skills\chatgpt-image2"
Write-Host "     python scripts\run.py auth_manager.py setup"
Write-Host ""
Write-Host "  2. (オプション) Gemini 認証:"
Write-Host "     python $skillDest\scripts\gemini_browser.py --auth-setup"
Write-Host ""
Write-Host "  3. Claude Code で起動:"
Write-Host "     『このスタイルでスライド作って』+ 画像添付 + 内容"
Write-Host ""
