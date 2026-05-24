# autodeck Bundle セットアップスクリプト (Windows)
# 使い方: .\INSTALL.ps1

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "=== autodeck Bundle Setup ===" -ForegroundColor Cyan
Write-Host ""

$srcDir = $PSScriptRoot
$skillsRoot = "$env:USERPROFILE\.claude\skills"

# 0. 事前チェック
Write-Host "[0/6] 事前チェック..." -ForegroundColor Yellow

# 0a. PowerShell ExecutionPolicy
$policy = Get-ExecutionPolicy -Scope CurrentUser
if ($policy -eq "Restricted" -or $policy -eq "AllSigned") {
    Write-Host "  PowerShell ExecutionPolicy が制限的です: $policy" -ForegroundColor Red
    Write-Host "  事前に以下を1回実行してください:"
    Write-Host "    Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned"
    exit 1
}
Write-Host "  OK ExecutionPolicy: $policy" -ForegroundColor Green

# 0b. Chrome 存在確認
$chromePaths = @(
    "C:\Program Files\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
)
$chromeFound = $false
foreach ($p in $chromePaths) {
    if (Test-Path $p) { $chromeFound = $true; break }
}
if (-not $chromeFound) {
    Write-Host "  Google Chrome が見つかりません" -ForegroundColor Red
    Write-Host "  https://www.google.com/chrome/ からインストールしてください"
    exit 1
}
Write-Host "  OK Google Chrome 検出" -ForegroundColor Green

# 0c. Claude Code 存在確認
$claudeCmd = Get-Command claude -ErrorAction SilentlyContinue
if (-not $claudeCmd) {
    Write-Host "  Claude Code (claude コマンド) が見つかりません" -ForegroundColor Yellow
    Write-Host "  https://claude.com/claude-code からインストールしてください"
    Write-Host "  (スキル配置のみ続行する場合は Enter、中止は Ctrl+C)"
    Read-Host
} else {
    Write-Host "  OK Claude Code 検出" -ForegroundColor Green
}

# 1. Python 確認
Write-Host ""
Write-Host "[1/6] Python 確認..."
$pythonVer = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Python が見つかりません" -ForegroundColor Red
    Write-Host "  https://www.python.org/ から 3.10+ をインストールしてください"
    Write-Host "  ※インストール時『Add Python to PATH』を必ずチェック"
    exit 1
}
# バージョン 3.10+ チェック
$verMatch = $pythonVer -match "Python (\d+)\.(\d+)"
if ($verMatch) {
    $major = [int]$Matches[1]
    $minor = [int]$Matches[2]
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
        Write-Host "  Python 3.10 以上が必要です (現在: $pythonVer)" -ForegroundColor Red
        exit 1
    }
}
Write-Host "  OK $pythonVer" -ForegroundColor Green

# 2. 依存パッケージ
Write-Host ""
Write-Host "[2/6] 依存パッケージインストール..."
python -m pip install --upgrade pip --quiet 2>&1 | Out-Null
python -m pip install pillow pyyaml patchright openai --quiet 2>&1 | Out-Null
Write-Host "  OK pillow / pyyaml / patchright / openai" -ForegroundColor Green

# 3. Playwright Chromium 取得
Write-Host ""
Write-Host "[3/6] Playwright Chromium セットアップ..."
python -m patchright install chromium 2>&1 | Out-Null
Write-Host "  OK Chromium" -ForegroundColor Green

# 4. スキル配置
Write-Host ""
Write-Host "[4/6] スキル配置..."
New-Item -ItemType Directory -Force -Path $skillsRoot | Out-Null

foreach ($skill in @("autodeck", "chatgpt-image2")) {
    $dest = Join-Path $skillsRoot $skill
    $src = Join-Path $srcDir "skills\$skill"

    if (-not (Test-Path $src)) {
        Write-Host "  $skill ソースなし、スキップ: $src" -ForegroundColor Yellow
        continue
    }

    if (Test-Path $dest) {
        Write-Host "  $skill 既存、上書きしますか? (Y/N)" -ForegroundColor Yellow
        $reply = Read-Host
        if ($reply -ne "Y" -and $reply -ne "y") {
            Write-Host "  $skill スキップ"
            continue
        }
        Remove-Item -Recurse -Force $dest
    }

    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Recurse -Force -Path "$src\*" -Destination $dest -Exclude @("__pycache__", "data", "output", ".venv")
    Write-Host "  OK $skill -> $dest" -ForegroundColor Green
}

# 5. autodeck の generate.py 内パス修正(chatgpt-image2をユーザースキル配下に)
Write-Host ""
Write-Host "[5/6] パス参照を調整..."
$generatePath = "$skillsRoot\autodeck\scripts\generate.py"
if (Test-Path $generatePath) {
    $content = Get-Content $generatePath -Raw
    $newPath = ($skillsRoot -replace '\\','/') + "/chatgpt-image2"
    $content = $content -replace 'Path\("C:/programing/.claude/skills/chatgpt-image2"\)', "Path(`"$newPath`")"
    Set-Content -Path $generatePath -Value $content -Encoding UTF8
    Write-Host "  OK generate.py パス更新" -ForegroundColor Green
}

$geminiPath = "$skillsRoot\autodeck\scripts\gemini_browser.py"
if (Test-Path $geminiPath) {
    $content = Get-Content $geminiPath -Raw
    $newPath = ($skillsRoot -replace '\\','/') + "/chatgpt-image2"
    $content = $content -replace 'Path\("C:/programing/.claude/skills/chatgpt-image2"\)', "Path(`"$newPath`")"
    Set-Content -Path $geminiPath -Value $content -Encoding UTF8
    Write-Host "  OK gemini_browser.py パス更新" -ForegroundColor Green
}

# 6. 出力先フォルダ設定
Write-Host ""
Write-Host "[6/6] 出力先フォルダ設定..." -ForegroundColor Yellow
$defaultOutputRoot = "C:\autodeck"
Write-Host "  生成スライドの保存先 (Enterでデフォルト: $defaultOutputRoot)"
$outputInput = Read-Host "  出力先"
if ([string]::IsNullOrWhiteSpace($outputInput)) {
    $outputRoot = $defaultOutputRoot
} else {
    $outputRoot = $outputInput
}

# 実フォルダ作成
New-Item -ItemType Directory -Force -Path $outputRoot | Out-Null
Write-Host "  OK 出力先: $outputRoot" -ForegroundColor Green

# config.json に保存
$configDir = "$skillsRoot\autodeck\data"
$configPath = "$configDir\config.json"
New-Item -ItemType Directory -Force -Path $configDir | Out-Null

$outputRootForJson = $outputRoot -replace '\\','/'
$configJson = @"
{
  "output_root": "$outputRootForJson",
  "project_subdir_format": "{ts}_{name}",
  "default_engine": "auto",
  "default_quality": "high"
}
"@
Set-Content -Path $configPath -Value $configJson -Encoding UTF8
Write-Host "  OK config.json 保存: $configPath" -ForegroundColor Green

# 完了
Write-Host ""
Write-Host "=== セットアップ完了 ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "次のステップ (以下のいずれかを選択):"
Write-Host ""
Write-Host "  【方法A: OpenAI API (推奨・最速・最安定)】" -ForegroundColor Green
Write-Host "     1. https://platform.openai.com/api-keys でキー取得 (Tier1以上)"
Write-Host "     2. PowerShell で環境変数を設定:"
Write-Host "        `$env:OPENAI_API_KEY = `"sk-...`""
Write-Host "        (永続化: [Environment]::SetEnvironmentVariable('OPENAI_API_KEY','sk-...','User'))"
Write-Host ""
Write-Host "  【方法B: ChatGPT Web (Plus月額 / 1日制限あり)】" -ForegroundColor Yellow
Write-Host "     cd `"$skillsRoot\chatgpt-image2`""
Write-Host "     python scripts\run.py auth_manager.py setup"
Write-Host ""
Write-Host "  【方法C: Gemini (無料・UI不安定)】" -ForegroundColor Yellow
Write-Host "     cd `"$skillsRoot\autodeck`""
Write-Host "     python scripts\gemini_browser.py --auth-setup"
Write-Host ""
Write-Host "  Claude Code で起動:" -ForegroundColor White
Write-Host "     『このスタイルでスライド作って』+ 画像添付 + 内容指定"
Write-Host ""
