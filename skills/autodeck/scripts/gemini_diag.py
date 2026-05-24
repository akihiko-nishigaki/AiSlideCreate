#!/usr/bin/env python3
"""Gemini UI診断スクリプト - 現在のページ構造を可視化"""
from __future__ import annotations

import sys
import time
from pathlib import Path

CHATGPT_SKILL_PATH = Path("C:/programing/.claude/skills/chatgpt-image2")
sys.path.insert(0, str(CHATGPT_SKILL_PATH / "scripts"))

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

from patchright.sync_api import sync_playwright

GEMINI_PROFILE_DIR = Path.home() / ".claude" / "skills" / "autodeck" / "data" / "gemini_profile"
OUTPUT_DIR = Path("C:/Users/akihi/.claude/skills/autodeck/output/gemini-test")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            user_data_dir=str(GEMINI_PROFILE_DIR),
            channel="chrome",
            headless=True,
            no_viewport=True,
            ignore_default_args=["--enable-automation"],
            args=["--disable-blink-features=AutomationControlled", "--no-sandbox"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://gemini.google.com/app", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)

        print(f"URL: {page.url}")
        print(f"Title: {page.title()}")

        # スクリーンショット
        screenshot_path = str(OUTPUT_DIR / "gemini_initial.png")
        page.screenshot(path=screenshot_path, full_page=False)
        print(f"Screenshot: {screenshot_path}")

        # ボタン列挙
        print("\n=== Visible Buttons ===")
        btns = page.locator("button").all()
        for i, btn in enumerate(btns[:40]):
            try:
                if not btn.is_visible():
                    continue
                label = btn.get_attribute("aria-label") or ""
                text = (btn.inner_text() or "").strip()[:40]
                if label or text:
                    print(f"  [{i}] label='{label[:60]}' text='{text}'")
            except Exception:
                pass

        # メニュー項目列挙
        print("\n=== Menu items (role=menuitem) ===")
        items = page.locator('[role="menuitem"]').all()
        for i, it in enumerate(items[:20]):
            try:
                if not it.is_visible():
                    continue
                text = (it.inner_text() or "").strip()[:60]
                print(f"  [{i}] {text}")
            except Exception:
                pass

        # "ツール"を含む要素
        print("\n=== Elements containing 'ツール' or 'Tools' ===")
        for keyword in ["ツール", "Tools", "画像", "image"]:
            try:
                loc = page.get_by_text(keyword, exact=False)
                count = loc.count()
                if count > 0:
                    print(f"  '{keyword}': {count} matches")
                    for i in range(min(count, 5)):
                        try:
                            el = loc.nth(i)
                            if el.is_visible():
                                tag = el.evaluate("e => e.tagName")
                                txt = (el.inner_text() or "")[:60]
                                print(f"    - <{tag}> {txt}")
                        except Exception:
                            pass
            except Exception:
                pass

        ctx.close()


if __name__ == "__main__":
    main()
