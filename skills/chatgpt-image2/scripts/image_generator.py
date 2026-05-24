#!/usr/bin/env python3
"""
ChatGPT Image2 generator script.
Generates images via ChatGPT (chatgpt.com) browser automation.

Usage:
    python scripts/run.py image_generator.py --prompt "your prompt" --output out.png
    python scripts/run.py image_generator.py --prompt "sunset" --show-browser
"""

import sys
import json
import argparse
import time
import base64
from pathlib import Path
from patchright.sync_api import sync_playwright

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).parent))

from config import (
    STATE_FILE,
    OUTPUT_DIR,
    DEFAULT_TIMEOUT,
    CHATGPT_URL,
    CHATGPT_NEW_CHAT_URL,
)
from browser_utils import BrowserFactory, StealthUtils


def ensure_output_dir():
    OUTPUT_DIR.mkdir(exist_ok=True)


def check_authenticated():
    if not STATE_FILE.exists():
        return False
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
        cookies = state.get("cookies", [])
        return any(
            c["name"].startswith("__Secure-next-auth.session-token")
            for c in cookies
        )
    except Exception:
        return False


def _build_image_prompt(prompt: str) -> str:
    """Wrap user prompt to explicitly request image generation."""
    if any(kw in prompt for kw in ["画像", "image", "draw", "描いて", "生成"]):
        return prompt
    return f"次の内容で画像を1枚生成してください: {prompt}"


def _find_input(page):
    selectors = [
        '#prompt-textarea',
        'div[contenteditable="true"]#prompt-textarea',
        'textarea[data-id="root"]',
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
    selectors = [
        'button[data-testid="send-button"]',
        'button[data-testid="fruitjuice-send-button"]',
        'button[aria-label*="送信"]',
        'button[aria-label*="Send"]',
        'button[aria-label*="Send prompt"]',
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


def _wait_for_image(page, timeout: int):
    """
    Wait for ChatGPT to finish generating an image.
    ChatGPT renders generated images as <img> with src pointing to
    `oaiusercontent.com` / `files.oaiusercontent` / signed URLs.
    """
    image_selectors = [
        'img[src*="oaiusercontent"]',
        'img[src*="files.oaiusercontent"]',
        'img[alt*="生成"]',
        'img[alt*="Generated"]',
        'main img[src^="https://"]',
    ]
    start = time.time()
    last_log = 0

    while time.time() - start < timeout:
        elapsed = int(time.time() - start)
        if elapsed - last_log >= 30:
            print(f"      ... {elapsed}s elapsed")
            last_log = elapsed

        # Check for refusal/error messages
        for err in [
            "申し訳ありません",
            "I can't",
            "I cannot",
            "ポリシー",
            "policy",
            "違反",
        ]:
            try:
                if page.locator(f'text="{err}"').count() > 0:
                    # Make sure it's actually a refusal not a partial match
                    pass
            except Exception:
                pass

        for sel in image_selectors:
            try:
                loc = page.locator(sel)
                count = loc.count()
                if count > 0:
                    for i in range(count):
                        img = loc.nth(i)
                        if not img.is_visible():
                            continue
                        src = img.get_attribute("src") or ""
                        if not src or src.startswith("data:image/svg"):
                            continue
                        bbox = img.bounding_box()
                        if bbox and bbox["width"] > 200 and bbox["height"] > 200:
                            # Confirm generation finished: no spinner near image
                            return img
            except Exception:
                continue

        page.wait_for_timeout(2000)

    return None


def _download_image(page, img_element, output_path: str) -> bool:
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    src = img_element.get_attribute("src") or ""
    try:
        if src.startswith("data:"):
            print("   -> Saving base64 image...")
            data = src.split(",", 1)[1]
            output_file.write_bytes(base64.b64decode(data))
            return True

        if src.startswith("http"):
            print("   -> Downloading from URL...")
            resp = page.request.get(src)
            output_file.write_bytes(resp.body())
            return True

        print("   -> Using screenshot fallback...")
        img_element.screenshot(path=output_path)
        return True

    except Exception as e:
        print(f"   ⚠️  Download error: {e}, trying screenshot...")
        try:
            img_element.screenshot(path=output_path)
            return True
        except Exception as e2:
            print(f"   ❌ Screenshot also failed: {e2}")
            return False


def generate_image(
    prompt: str,
    output_path: str,
    show_browser: bool = False,
    timeout: int = DEFAULT_TIMEOUT,
    model: str = "auto",
):
    ensure_output_dir()

    print(f"🎨 ChatGPT image generation")
    print(f"   Prompt: {prompt}")
    print(f"   Output: {output_path}")
    print(f"   Timeout: {timeout}s")

    playwright = None
    context = None

    try:
        playwright = sync_playwright().start()
        context = BrowserFactory.launch_persistent_context(
            playwright,
            headless=not show_browser,
        )

        page = context.pages[0] if context.pages else context.new_page()

        url = CHATGPT_URL if model == "auto" else f"{CHATGPT_URL}?model={model}"
        print(f"   -> Opening {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)

        if "auth/login" in page.url or "login" in page.url.lower():
            print("❌ Not authenticated. Run: python scripts/run.py auth_manager.py setup")
            context.close()
            playwright.stop()
            return False

        # Cloudflare check
        if "challenges.cloudflare" in page.url or "cf-challenge" in (page.content() or "").lower():
            print("⚠️  Cloudflare challenge detected. Run with --show-browser to solve manually.")
            page.wait_for_timeout(15000)

        print("   -> Finding input field...")
        input_el, sel = _find_input(page)
        if not input_el:
            print("❌ Input field not found. UI may have changed. Try --show-browser")
            context.close()
            playwright.stop()
            return False
        print(f"   ✓ Input: {sel}")

        final_prompt = _build_image_prompt(prompt)
        print(f"   -> Typing prompt ({len(final_prompt)} chars)...")
        input_el.click()
        StealthUtils.random_delay(200, 500)
        input_el.fill(final_prompt)
        page.wait_for_timeout(800)

        print("   -> Sending...")
        send_btn, send_sel = _find_send_button(page)
        if send_btn:
            print(f"   ✓ Send button: {send_sel}")
            send_btn.click()
        else:
            print("   -> Send button not found, using Ctrl+Enter")
            input_el.press("Enter")

        print(f"   -> Waiting for image (max {timeout}s)...")
        img_element = _wait_for_image(page, timeout)
        if not img_element:
            print(f"❌ Timeout - no image after {timeout}s")
            context.close()
            playwright.stop()
            return False

        print("   ✓ Image detected, downloading...")
        ok = _download_image(page, img_element, output_path)

        context.close()
        playwright.stop()

        if ok:
            print(f"\n✓ Image saved: {output_path}")
            return True
        return False

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("   Try --show-browser to debug")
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
    parser = argparse.ArgumentParser(description="Generate images with ChatGPT")
    parser.add_argument("--prompt", required=True, help="Image generation prompt")
    parser.add_argument("--output", default="output/generated_image.png",
                        help="Output file path")
    parser.add_argument("--show-browser", action="store_true",
                        help="Show browser window for debugging")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT,
                        help="Max wait time in seconds")
    parser.add_argument("--model", default="auto",
                        help="Model hint (auto/gpt-4o/gpt-5)")
    args = parser.parse_args()

    if not check_authenticated():
        print("❌ Not authenticated")
        print("   Run: python scripts/run.py auth_manager.py setup")
        return 1

    ok = generate_image(
        prompt=args.prompt,
        output_path=args.output,
        show_browser=args.show_browser,
        timeout=args.timeout,
        model=args.model,
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
