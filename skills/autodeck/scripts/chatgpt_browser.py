#!/usr/bin/env python3
"""
ChatGPT Image 2.0 拡張版: 参考画像アップロード対応

既存の chatgpt-image2 スキルを利用しつつ、画像アップロード機能を追加。
ベースラインファイル(image_generator.py)を改変せず、
browser_utils/configをimportして独自処理を実装。

使い方:
    python chatgpt_image_with_reference.py \
        --prompt "ref1のスタイルで AI副業のスライド" \
        --reference-image samples/library/brain-style/ref1.jpg \
        --output output/slide.png
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import time
from pathlib import Path

# chatgpt-image2スキルのパスを追加
SKILL_PATH = Path("C:/programing/.claude/skills/chatgpt-image2")
SCRIPTS_PATH = SKILL_PATH / "scripts"

if not SCRIPTS_PATH.exists():
    print(f"chatgpt-image2スキルが見つかりません: {SCRIPTS_PATH}")
    print("代替: nanobanana-pro等の別エンジンを使用してください")
    sys.exit(1)

sys.path.insert(0, str(SCRIPTS_PATH))

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    from patchright.sync_api import sync_playwright
    from config import (
        STATE_FILE,
        OUTPUT_DIR,
        DEFAULT_TIMEOUT,
        CHATGPT_URL,
        CHATGPT_NEW_CHAT_URL,
    )
    from browser_utils import BrowserFactory, StealthUtils
except ImportError as e:
    print(f"必要な依存関係が見つかりません: {e}")
    print("chatgpt-image2スキルのvenvを使用してください:")
    print(f"  cd {SKILL_PATH}")
    print("  python scripts/run.py chatgpt_image_with_reference.py [...]")
    sys.exit(1)


def check_authenticated():
    """認証状態確認"""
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


def _find_input(page):
    """プロンプト入力欄を探す"""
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
    """送信ボタンを探す"""
    selectors = [
        'button[data-testid="send-button"]',
        'button[data-testid="fruitjuice-send-button"]',
        'button[aria-label*="送信"]',
        'button[aria-label*="Send"]',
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
    """
    参考画像をChatGPTにアップロード

    複数のセレクタを試す:
    1. 隠しfile inputに直接 set_input_files
    2. クリップアイコンをクリック→ファイル選択
    """
    print(f"   -> Uploading reference image: {image_path.name}")

    # 方法1: 隠しfile inputを直接探す（最も安定）
    file_input_selectors = [
        'input[type="file"]',
        'input[accept*="image"]',
        'input[multiple]',
    ]

    for sel in file_input_selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                file_input = loc.first
                file_input.set_input_files(str(image_path))
                print(f"   ✓ Upload via input[type=file]: {sel}")
                # アップロード完了を待つ（プレビューサムネイル出現を確認）
                time.sleep(3)
                # サムネイル確認
                preview_selectors = [
                    'img[alt*="Uploaded"]',
                    'img[alt*="アップロード"]',
                    'div[role="img"]',
                    'img[src^="blob:"]',
                ]
                for psel in preview_selectors:
                    try:
                        if page.locator(psel).count() > 0:
                            print(f"   ✓ Preview detected: {psel}")
                            return True
                    except Exception:
                        continue
                # プレビュー確認できなくてもセット完了なら成功扱い
                return True
        except Exception as e:
            print(f"   - {sel} failed: {e}")
            continue

    # 方法2: 添付ボタン経由
    attach_selectors = [
        'button[aria-label*="Attach"]',
        'button[aria-label*="添付"]',
        'button[aria-label*="ファイル"]',
        'button:has(svg[class*="paperclip"])',
    ]

    for sel in attach_selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                btn = loc.first
                if btn.is_visible():
                    # ファイル選択ダイアログを準備
                    with page.expect_file_chooser() as fc_info:
                        btn.click()
                    file_chooser = fc_info.value
                    file_chooser.set_files(str(image_path))
                    print(f"   ✓ Upload via button: {sel}")
                    time.sleep(3)
                    return True
        except Exception as e:
            continue

    print("   ❌ Could not find upload mechanism")
    return False


def _wait_for_image(page, timeout: int):
    """生成画像の出現を待つ"""
    image_selectors = [
        'img[src*="oaiusercontent"]',
        'img[src*="files.oaiusercontent"]',
        'img[alt*="生成"]',
        'img[alt*="Generated"]',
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
                    # 最新（最後）の生成画像を取得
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
    """画像をダウンロード"""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    src = img_element.get_attribute("src") or ""
    try:
        if src.startswith("data:"):
            data = src.split(",", 1)[1]
            output_file.write_bytes(base64.b64decode(data))
            return True

        if src.startswith("http"):
            resp = page.request.get(src)
            output_file.write_bytes(resp.body())
            return True

        img_element.screenshot(path=output_path)
        return True
    except Exception as e:
        try:
            img_element.screenshot(path=output_path)
            return True
        except Exception:
            return False


def generate_with_reference(
    prompt: str,
    output_path: str,
    reference_image: Path | None = None,
    show_browser: bool = False,
    timeout: int = DEFAULT_TIMEOUT,
):
    """参考画像付き画像生成"""
    OUTPUT_DIR.mkdir(exist_ok=True)

    print(f"ChatGPT image generation with reference")
    print(f"   Prompt: {prompt[:80]}...")
    print(f"   Reference: {reference_image}")
    print(f"   Output: {output_path}")

    if not check_authenticated():
        print("Not authenticated. Run:")
        print(f"  cd {SKILL_PATH}")
        print("  python scripts/run.py auth_manager.py setup")
        return False

    playwright = None
    context = None

    try:
        playwright = sync_playwright().start()
        context = BrowserFactory.launch_persistent_context(
            playwright,
            headless=not show_browser,
        )

        page = context.pages[0] if context.pages else context.new_page()

        print(f"   -> Opening fresh ChatGPT chat")
        page.goto(CHATGPT_NEW_CHAT_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)

        if "auth/login" in page.url:
            print("Auth required")
            return False

        # Continue as / no-auth-login modalを閉じる
        # 注意: 「ログイン」ボタンは押してはダメ。
        # 「Continue as <email>」「続行」「Stay logged in」「閉じる」を優先
        modal_selectors = [
            'button:has-text("Continue as")',
            'button:has-text("続行")',
            'button:has-text("Stay logged in")',
            'button:has-text("ログインしたまま")',
            '[data-testid="modal-no-auth-login"] button[aria-label*="Close"]',
            '[data-testid="modal-no-auth-login"] button[aria-label*="閉じる"]',
            '[data-testid="modal-no-auth-login"] svg[aria-label*="Close"]',
        ]
        for msel in modal_selectors:
            try:
                loc = page.locator(msel)
                if loc.count() > 0:
                    btn = loc.first
                    if btn.is_visible():
                        print(f"   -> Dismissing modal: {msel}")
                        btn.click(force=True, timeout=3000)
                        page.wait_for_timeout(2000)
                        break
            except Exception:
                continue

        # ESCキーでモーダル閉じる試行（保険）
        try:
            page.keyboard.press("Escape")
            page.wait_for_timeout(1500)
            page.keyboard.press("Escape")
            page.wait_for_timeout(1000)
        except Exception:
            pass

        # 参考画像をアップロード
        if reference_image and reference_image.exists():
            ok = _upload_reference_image(page, reference_image)
            if not ok:
                print("⚠️  Reference upload failed - continuing with text only")
            else:
                # アップロード後、画像参照を促すプロンプト調整
                if "look at" not in prompt.lower() and "参考" not in prompt:
                    prompt = (
                        f"添付した参考画像のスタイルを真似て、以下の内容で画像を生成してください:\n\n{prompt}"
                    )

        # プロンプト入力
        print("   -> Finding input field...")
        input_el, sel = _find_input(page)
        if not input_el:
            return False

        input_el.click()
        StealthUtils.random_delay(200, 500)
        input_el.fill(prompt)
        page.wait_for_timeout(800)

        # 送信 (Ctrl+Enter優先・UIクリックは不安定なため)
        print("   -> Sending via Ctrl+Enter")
        try:
            input_el.focus()
            page.wait_for_timeout(200)
            # Ctrl+Enterで送信 (ChatGPTの標準ショートカット)
            page.keyboard.press("Control+Enter")
            page.wait_for_timeout(500)
            # 送信されたか確認するため、入力欄が空になるか待つ
            try:
                page.wait_for_function(
                    "() => { const el = document.querySelector('#prompt-textarea, div[contenteditable=\"true\"]'); return !el || !el.textContent || el.textContent.length < 10; }",
                    timeout=5000,
                )
                print("   ✓ Sent (input cleared)")
            except Exception:
                # 入力が消えなければEnter単独で再試行
                print("   -> Retry with Enter alone")
                input_el.press("Enter")
                page.wait_for_timeout(500)
        except Exception as ex:
            print(f"   -> Ctrl+Enter failed: {ex}, fallback to Enter")
            try:
                input_el.press("Enter")
            except Exception:
                # 最終手段: 送信ボタンクリック
                send_btn, _ = _find_send_button(page)
                if send_btn:
                    send_btn.click()

        # 生成待ち
        print(f"   -> Waiting for image (max {timeout}s)...")
        img_element = _wait_for_image(page, timeout)
        if not img_element:
            # 診断情報を保存
            diag_dir = Path(output_path).parent / "_diagnostics"
            diag_dir.mkdir(parents=True, exist_ok=True)
            import datetime
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            try:
                screenshot_path = diag_dir / f"timeout_{stamp}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"\n=== 診断情報 ===")
                print(f"スクリーンショット: {screenshot_path}")
            except Exception as ex:
                print(f"スクリーンショット失敗: {ex}")

            # ページの主要テキストを抽出（エラー・拒否メッセージ検出）
            try:
                main_text = page.locator("main").inner_text(timeout=5000)
                text_path = diag_dir / f"timeout_{stamp}.txt"
                text_path.write_text(main_text, encoding="utf-8")
                print(f"主要テキスト: {text_path}")
                # 既知のエラーメッセージ検出
                lower_text = main_text.lower()
                for marker in [
                    ("rate limit", "レート制限"),
                    ("usage limit", "使用制限"),
                    ("limit reached", "制限到達"),
                    ("申し訳ありません", "拒否"),
                    ("policy", "ポリシー違反"),
                    ("can't", "生成不可"),
                    ("cannot", "生成不可"),
                    ("upgrade", "プラン制限"),
                    ("プラン", "プラン関連"),
                ]:
                    if marker[0] in lower_text or marker[0] in main_text:
                        print(f"⚠️  検出: {marker[1]} ('{marker[0]}')")
            except Exception as ex:
                print(f"テキスト取得失敗: {ex}")

            # 現在URLも記録
            try:
                print(f"現在URL: {page.url}")
            except Exception:
                pass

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
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", default="output/generated.png")
    parser.add_argument("--reference-image", type=str, help="参考画像パス")
    parser.add_argument("--show-browser", action="store_true")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    args = parser.parse_args()

    ref_path = Path(args.reference_image) if args.reference_image else None
    if ref_path and not ref_path.exists():
        print(f"参考画像が見つかりません: {ref_path}")
        return 1

    ok = generate_with_reference(
        prompt=args.prompt,
        output_path=args.output,
        reference_image=ref_path,
        show_browser=args.show_browser,
        timeout=args.timeout,
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
