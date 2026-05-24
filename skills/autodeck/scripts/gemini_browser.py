#!/usr/bin/env python3
"""
Gemini ブラウザ操作による画像生成 (Playwright)

gemini.google.com の NanoBanana (画像を作成) ツールをPlaywrightで自動操作。
chatgpt-image2のbrowser_utils/configを再利用し、Gemini専用のプロファイルで動作。

使い方:
    # 通常生成
    python gemini_image_with_reference.py \
        --prompt "..." \
        --output output/slide.png

    # 参考画像付き
    python gemini_image_with_reference.py \
        --prompt "ref1スタイルで AI副業のスライド" \
        --reference-image samples/library/brain-style/ref1.jpg \
        --output output/slide.png

    # 初回認証 (Google account)
    python gemini_image_with_reference.py --auth-setup
"""
from __future__ import annotations

import argparse
import base64
import os
import sys
import time
from pathlib import Path
from typing import Optional

# chatgpt-image2 のbrowser_utils を再利用
CHATGPT_SKILL_PATH = Path("C:/programing/.claude/skills/chatgpt-image2")
SCRIPTS_PATH = CHATGPT_SKILL_PATH / "scripts"

if not SCRIPTS_PATH.exists():
    print(f"chatgpt-image2 が見つかりません: {SCRIPTS_PATH}")
    sys.exit(1)

sys.path.insert(0, str(SCRIPTS_PATH))

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    from patchright.sync_api import sync_playwright
    from browser_utils import StealthUtils
except ImportError as e:
    print(f"依存関係が見つかりません: {e}")
    print(f"chatgpt-image2 のvenvを使用してください:")
    print(f"  cd {CHATGPT_SKILL_PATH}")
    print(f"  python scripts/run.py gemini_image_with_reference.py [...]")
    sys.exit(1)


# Gemini専用ブラウザプロファイル（ChatGPTと分離）
GEMINI_PROFILE_DIR = Path.home() / ".claude" / "skills" / "autodeck" / "data" / "gemini_profile"

# Gemini URL
GEMINI_URL = "https://gemini.google.com/app"
GEMINI_NEW_CHAT_URL = "https://gemini.google.com/app"

DEFAULT_TIMEOUT = 240


def launch_gemini_context(playwright, headless: bool = True):
    """Gemini専用のpersistent contextを起動"""
    GEMINI_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"   -> Using Gemini profile: {GEMINI_PROFILE_DIR}")

    context = playwright.chromium.launch_persistent_context(
        user_data_dir=str(GEMINI_PROFILE_DIR),
        channel="chrome",
        headless=headless,
        no_viewport=True,
        ignore_default_args=["--enable-automation"],
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--no-sandbox",
        ],
    )
    return context


def auth_setup(max_wait_sec: int = 300):
    """初回認証セットアップ（ブラウザを開いて手動ログイン・自動検出）"""
    print("=== Gemini Auth Setup ===")
    print("ブラウザが開きます。Googleアカウントでログインしてください。")
    print(f"最大{max_wait_sec}秒待機。ログイン完了を自動検出します。")

    with sync_playwright() as p:
        context = launch_gemini_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(GEMINI_URL, wait_until="domcontentloaded", timeout=60000)

        # ログイン完了を自動検出 (gemini.google.com にいて、signin系URLでなくなる)
        print("\nログイン完了を待機中...")
        start = time.time()
        logged_in = False
        while time.time() - start < max_wait_sec:
            try:
                url = page.url
                # gemini.google.com にいて、認証系URLでない = ログイン完了
                if "gemini.google.com" in url and "accounts.google" not in url and "signin" not in url.lower():
                    # 入力欄が見えるか確認 (Geminiのチャット画面に到達した証)
                    input_visible = False
                    try:
                        loc = page.locator('rich-textarea div[contenteditable="true"], div[contenteditable="true"][role="textbox"]')
                        if loc.count() > 0 and loc.first.is_visible():
                            input_visible = True
                    except Exception:
                        pass
                    if input_visible:
                        logged_in = True
                        break
            except Exception:
                pass
            elapsed = int(time.time() - start)
            if elapsed % 15 == 0:
                print(f"  ... {elapsed}秒経過")
            time.sleep(2)

        if logged_in:
            print(f"\n✓ ログイン検出 ({int(time.time()-start)}秒)")
            print("セッションを保存中...")
            page.wait_for_timeout(3000)
            context.close()
            print(f"✓ プロファイル保存: {GEMINI_PROFILE_DIR}")
            return 0
        else:
            print(f"\n❌ {max_wait_sec}秒以内にログインが完了しませんでした")
            context.close()
            return 1


def _find_tools_button(page):
    """「ツール」ボタンを探す（NanoBanana選択用）"""
    selectors = [
        'button[aria-label*="ツール"]',
        'button[aria-label*="Tools"]',
        'button:has-text("ツール")',
        'button:has-text("Tools")',
        '[data-test-id="tools-button"]',
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                btn = loc.first
                if btn.is_visible():
                    return btn, sel
        except Exception:
            continue
    return None, None


def _find_image_create_option(page):
    """「画像を作成」オプションを探す（NanoBanana有効化）"""
    selectors = [
        'button:has-text("画像を作成")',
        'button:has-text("Create images")',
        '[role="menuitem"]:has-text("画像")',
        '[role="menuitem"]:has-text("Image")',
        'div:has-text("画像を作成")',
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                el = loc.first
                if el.is_visible():
                    return el, sel
        except Exception:
            continue
    return None, None


def _find_input(page):
    """入力欄を探す"""
    selectors = [
        'rich-textarea div[contenteditable="true"]',
        'div[contenteditable="true"][role="textbox"]',
        'div[contenteditable="true"]',
        'textarea',
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                el = loc.first
                if el.is_visible():
                    return el, sel
        except Exception:
            continue
    return None, None


def _find_send_button(page):
    """送信ボタンを探す"""
    selectors = [
        'button[aria-label*="送信"]',
        'button[aria-label*="Send"]',
        'button[aria-label*="プロンプト"]',
        'button[mat-icon-button]:has(mat-icon)',
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                for i in range(loc.count()):
                    btn = loc.nth(i)
                    if btn.is_visible() and btn.is_enabled():
                        return btn, sel
        except Exception:
            continue
    return None, None


def _upload_reference_image(page, image_path: Path) -> bool:
    """参考画像をGeminiにアップロード"""
    print(f"   -> Uploading reference: {image_path.name}")

    file_input_selectors = [
        'input[type="file"]',
        'input[accept*="image"]',
    ]

    for sel in file_input_selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                file_input = loc.first
                file_input.set_input_files(str(image_path))
                print(f"   ✓ Upload via {sel}")
                time.sleep(3)
                return True
        except Exception:
            continue

    # 添付ボタン経由
    attach_selectors = [
        'button[aria-label*="ファイル"]',
        'button[aria-label*="Add file"]',
        'button[aria-label*="Upload"]',
        'button:has(mat-icon[fonticon="add"])',
    ]

    for sel in attach_selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                btn = loc.first
                if btn.is_visible():
                    with page.expect_file_chooser() as fc_info:
                        btn.click()
                    file_chooser = fc_info.value
                    file_chooser.set_files(str(image_path))
                    print(f"   ✓ Upload via button: {sel}")
                    time.sleep(3)
                    return True
        except Exception:
            continue

    print("   ❌ Upload mechanism not found")
    return False


def _wait_for_image(page, timeout: int):
    """生成画像の出現を待つ"""
    image_selectors = [
        'img[src*="googleusercontent"]',
        'img[alt*="Generated"]',
        'img[alt*="生成"]',
        'main img[src^="data:image"]',
        'main img[src^="blob:"]',
        'response-element img',
    ]
    start = time.time()
    last_log = 0

    while time.time() - start < timeout:
        elapsed = int(time.time() - start)
        if elapsed - last_log >= 30:
            print(f"      ... {elapsed}s elapsed")
            last_log = elapsed

        for sel in image_selectors:
            try:
                loc = page.locator(sel)
                count = loc.count()
                if count > 0:
                    for i in range(count - 1, -1, -1):
                        img = loc.nth(i)
                        if not img.is_visible():
                            continue
                        src = img.get_attribute("src") or ""
                        if not src or src.startswith("data:image/svg"):
                            continue
                        bbox = img.bounding_box()
                        if bbox and bbox["width"] > 200 and bbox["height"] > 200:
                            return img
            except Exception:
                continue

        page.wait_for_timeout(2000)

    return None


def _download_image(page, img_element, output_path: str) -> bool:
    """画像ダウンロード"""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    src = img_element.get_attribute("src") or ""
    try:
        if src.startswith("data:"):
            data = src.split(",", 1)[1]
            output_file.write_bytes(base64.b64decode(data))
            return True

        if src.startswith("http") or src.startswith("blob:"):
            try:
                resp = page.request.get(src)
                output_file.write_bytes(resp.body())
                return True
            except Exception:
                img_element.screenshot(path=output_path)
                return True

        img_element.screenshot(path=output_path)
        return True

    except Exception:
        try:
            img_element.screenshot(path=output_path)
            return True
        except Exception:
            return False


def generate_with_gemini(
    prompt: str,
    output_path: str,
    reference_image: Optional[Path] = None,
    show_browser: bool = False,
    timeout: int = DEFAULT_TIMEOUT,
):
    """Geminiブラウザ自動化で画像生成"""
    print(f"=== Gemini browser image generation ===")
    print(f"   Prompt: {prompt[:80]}...")
    print(f"   Reference: {reference_image}")
    print(f"   Output: {output_path}")

    playwright = None
    context = None

    try:
        playwright = sync_playwright().start()
        context = launch_gemini_context(playwright, headless=not show_browser)

        page = context.pages[0] if context.pages else context.new_page()

        print("   -> Opening Gemini")
        page.goto(GEMINI_NEW_CHAT_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)

        # 認証チェック
        if "accounts.google" in page.url or "signin" in page.url.lower():
            print("\n❌ Not authenticated")
            print("Run: python scripts/gemini_image_with_reference.py --auth-setup")
            context.close()
            playwright.stop()
            return False

        # ツール → 画像を作成
        print("   -> Selecting 'Tools' → 'Create images'")
        tools_btn, tools_sel = _find_tools_button(page)
        if tools_btn:
            tools_btn.click()
            page.wait_for_timeout(1500)
            img_opt, img_sel = _find_image_create_option(page)
            if img_opt:
                img_opt.click()
                page.wait_for_timeout(1500)
                print(f"   ✓ Image mode enabled")
            else:
                print("   ⚠️  '画像を作成' option not found - continuing")
        else:
            print("   ⚠️  Tools button not found - continuing")

        # 参考画像アップロード
        if reference_image and reference_image.exists():
            ok = _upload_reference_image(page, reference_image)
            if ok:
                if "参考" not in prompt and "reference" not in prompt.lower():
                    prompt = (
                        f"添付した参考画像のスタイルを完全に再現して、"
                        f"以下の内容で新しい画像を生成してください:\n\n{prompt}"
                    )

        # プロンプト入力
        print("   -> Finding input field")
        input_el, sel = _find_input(page)
        if not input_el:
            print("❌ Input field not found")
            context.close()
            playwright.stop()
            return False

        input_el.click()
        StealthUtils.random_delay(200, 500)
        input_el.fill(prompt)
        page.wait_for_timeout(800)

        # 送信
        print("   -> Sending")
        send_btn, _ = _find_send_button(page)
        if send_btn:
            send_btn.click()
        else:
            input_el.press("Enter")

        # 生成待機
        print(f"   -> Waiting for image (max {timeout}s)")
        img_element = _wait_for_image(page, timeout)
        if not img_element:
            print("❌ Timeout")
            context.close()
            playwright.stop()
            return False

        # ダウンロード
        ok = _download_image(page, img_element, output_path)

        context.close()
        playwright.stop()

        if ok:
            print(f"\n✓ Saved: {output_path}")
        return ok

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        if context:
            try:
                context.close()
            except Exception:
                pass
        if playwright:
            try:
                playwright.stop()
            except Exception:
                pass
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", help="Generation prompt")
    parser.add_argument("--output", default="output/generated.png")
    parser.add_argument("--reference-image", type=str, help="Reference image path")
    parser.add_argument("--show-browser", action="store_true")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--auth-setup", action="store_true", help="Initial authentication")
    args = parser.parse_args()

    if args.auth_setup:
        auth_setup()
        return 0

    if not args.prompt:
        print("--prompt is required (or use --auth-setup)")
        return 1

    ref_path = Path(args.reference_image) if args.reference_image else None
    if ref_path and not ref_path.exists():
        print(f"Reference not found: {ref_path}")
        return 1

    ok = generate_with_gemini(
        prompt=args.prompt,
        output_path=args.output,
        reference_image=ref_path,
        show_browser=args.show_browser,
        timeout=args.timeout,
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
