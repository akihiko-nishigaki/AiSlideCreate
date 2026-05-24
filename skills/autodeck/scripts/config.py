#!/usr/bin/env python3
"""
autodeck 設定管理

config.json から output_root などを読み書き。
INSTALL 時にユーザー入力した値を保持し、generate.py が参照する。

設定ファイルの場所:
    ~/.claude/skills/autodeck/data/config.json

スキーマ:
    {
        "output_root": "C:/autodeck",     # 全プロジェクトの親フォルダ
        "project_subdir_format": "{ts}_{name}",  # サブフォルダ命名規則
        "default_engine": "auto",          # auto/openai/chatgpt/gemini
        "default_quality": "high"          # low/medium/high/auto
    }
"""
from __future__ import annotations

import json
import os
import platform
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


SKILL_ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = SKILL_ROOT / "data" / "config.json"


def _default_output_root() -> str:
    """OS依存のデフォルト出力先"""
    if platform.system() == "Windows":
        return "C:/autodeck"
    return str(Path.home() / "autodeck")


DEFAULT_CONFIG = {
    "output_root": _default_output_root(),
    "project_subdir_format": "{ts}_{name}",
    "default_engine": "auto",
    "default_quality": "high",
}


def load_config() -> dict:
    """config.json があれば読み込む、なければデフォルト"""
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            # マージしてデフォルトキーを保証
            merged = DEFAULT_CONFIG.copy()
            merged.update(data)
            return merged
        except Exception as e:
            print(f"   ! config.json 読み込み失敗: {e}, デフォルト使用")
    return DEFAULT_CONFIG.copy()


def save_config(config: dict):
    """config.json に保存"""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(
        json.dumps(config, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def get_output_root() -> Path:
    cfg = load_config()
    root = Path(cfg.get("output_root", _default_output_root()))
    root.mkdir(parents=True, exist_ok=True)
    return root


def _sanitize_name(name: str) -> str:
    """ファイル名に使えない文字を除去"""
    if not name:
        return ""
    # Windows禁止文字 + スペースをアンダースコアに
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = re.sub(r"\s+", "_", name.strip())
    return name[:50]  # 長すぎ防止


def make_project_dir(project_name: str = None) -> Path:
    """
    タイムスタンプ付きのプロジェクトフォルダを作成して返す

    例:
        C:\\autodeck\\20260525_124530_AI副業ロードマップ\\
    """
    root = get_output_root()
    cfg = load_config()
    fmt = cfg.get("project_subdir_format", "{ts}_{name}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = _sanitize_name(project_name)

    if safe_name:
        folder_name = fmt.replace("{ts}", ts).replace("{name}", safe_name)
    else:
        folder_name = ts

    # 末尾のアンダースコア除去
    folder_name = folder_name.rstrip("_")

    project_dir = root / folder_name
    project_dir.mkdir(parents=True, exist_ok=True)
    return project_dir


def main():
    """CLI: 設定確認 / 変更"""
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="現在の設定表示")
    parser.add_argument("--set-output-root", type=str, help="出力ルート設定")
    parser.add_argument("--reset", action="store_true", help="デフォルトに戻す")
    args = parser.parse_args()

    if args.reset:
        save_config(DEFAULT_CONFIG.copy())
        print(f"[OK] 設定をデフォルトに戻しました")
        print(json.dumps(DEFAULT_CONFIG, indent=2, ensure_ascii=False))
        return 0

    if args.set_output_root:
        cfg = load_config()
        cfg["output_root"] = args.set_output_root.replace("\\", "/")
        save_config(cfg)
        print(f"[OK] output_root = {cfg['output_root']}")
        # 実フォルダも作成
        Path(cfg["output_root"]).mkdir(parents=True, exist_ok=True)
        return 0

    if args.show or True:
        cfg = load_config()
        print("=== autodeck 設定 ===")
        print(f"設定ファイル: {CONFIG_FILE}")
        print(f"  存在: {CONFIG_FILE.exists()}")
        print()
        print(json.dumps(cfg, indent=2, ensure_ascii=False))
        return 0


if __name__ == "__main__":
    sys.exit(main())
