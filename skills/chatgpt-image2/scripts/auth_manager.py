#!/usr/bin/env python3
"""
Authentication manager for ChatGPT Image2 Generator.
Handles ChatGPT (chatgpt.com) authentication with persistent profile.

Usage:
    python scripts/run.py auth_manager.py setup    # Initial login
    python scripts/run.py auth_manager.py status   # Check status
    python scripts/run.py auth_manager.py clear    # Clear session
"""

import os
import sys
import json
import argparse
import re
import time
import base64
import subprocess
from pathlib import Path
from patchright.sync_api import sync_playwright

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).parent))

from config import (
    DATA_DIR,
    BROWSER_PROFILE_DIR,
    STATE_FILE,
    AUTH_INFO_FILE,
    CHATGPT_URL,
    CHATGPT_LOGIN_URL,
    CHATGPT_AUTH_COOKIE_NAMES,
)
from browser_utils import BrowserFactory


def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BROWSER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)


def _has_session_cookie(cookies):
    return any(
        c["name"].startswith("__Secure-next-auth.session-token")
        for c in cookies
    )


def check_status():
    if not STATE_FILE.exists():
        print("❌ Not authenticated")
        print("   Run: python scripts/run.py auth_manager.py setup")
        return False

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)

        cookies = state.get("cookies", [])
        if not cookies:
            print("❌ Not authenticated (no cookies)")
            return False

        if not _has_session_cookie(cookies):
            print("⚠️  Missing __Secure-next-auth.session-token")
            print("   Run: python scripts/run.py auth_manager.py setup")
            return False

        age_hours = (time.time() - STATE_FILE.stat().st_mtime) / 3600
        print("✓ Authenticated")
        print(f"  Session age: {age_hours:.1f} hours")
        print(f"  Total cookies: {len(cookies)}")

        if AUTH_INFO_FILE.exists():
            try:
                with open(AUTH_INFO_FILE, "r", encoding="utf-8") as f:
                    info = json.load(f)
                if "auth_date" in info:
                    print(f"  Auth date: {info['auth_date']}")
            except Exception:
                pass

        if age_hours > 24 * 30:
            print("⚠️  Session is over 30 days old, may need re-auth")

        return True

    except Exception as e:
        print(f"❌ Error reading state: {e}")
        return False


def _fetch_verification_code_via_gws(after_timestamp: float, timeout: int = 120) -> str:
    """
    Poll Gmail via `gws` CLI for a 6-digit ChatGPT verification code
    delivered after `after_timestamp` (unix seconds).
    Returns the code or empty string on timeout.
    """
    end = time.time() + timeout
    after_unix = int(after_timestamp)
    print(f"   -> Polling Gmail for verification code (after={after_unix})...")

    last_log = 0
    while time.time() < end:
        elapsed = int(time.time() - (end - timeout))
        if elapsed - last_log >= 15:
            print(f"      ... {elapsed}s waiting for email")
            last_log = elapsed

        try:
            list_cmd = [
                "gws", "gmail", "users", "messages", "list",
                "--params",
                json.dumps({
                    "userId": "me",
                    "maxResults": 5,
                    "q": f"from:noreply@tm.openai.com after:{after_unix}",
                }),
            ]
            r = subprocess.run(list_cmd, capture_output=True, text=True,
                               encoding="utf-8", timeout=30)
            if r.returncode != 0 or not r.stdout.strip():
                time.sleep(5)
                continue

            # Strip leading "Using keyring backend..." line if present
            stdout = r.stdout
            json_start = stdout.find("{")
            if json_start > 0:
                stdout = stdout[json_start:]
            data = json.loads(stdout)
            messages = data.get("messages", [])
            if not messages:
                time.sleep(5)
                continue

            for msg in messages:
                get_cmd = [
                    "gws", "gmail", "users", "messages", "get",
                    "--params",
                    json.dumps({
                        "userId": "me",
                        "id": msg["id"],
                        "format": "full",
                    }),
                ]
                r2 = subprocess.run(get_cmd, capture_output=True, text=True,
                                    encoding="utf-8", timeout=30)
                if r2.returncode != 0:
                    continue
                stdout2 = r2.stdout
                js2 = stdout2.find("{")
                if js2 > 0:
                    stdout2 = stdout2[js2:]
                msg_data = json.loads(stdout2)

                internal_date_ms = int(msg_data.get("internalDate", "0"))
                internal_sec = internal_date_ms / 1000
                if internal_sec < after_timestamp - 5:
                    continue

                # Body may be at payload.body.data, or nested in parts
                def _extract_body(payload):
                    body_data = payload.get("body", {}).get("data", "")
                    if body_data:
                        return body_data
                    for part in payload.get("parts", []) or []:
                        sub = _extract_body(part)
                        if sub:
                            return sub
                    return ""

                body_b64 = _extract_body(msg_data.get("payload", {}))
                if not body_b64:
                    continue
                try:
                    body_html = base64.urlsafe_b64decode(
                        body_b64 + "=" * (-len(body_b64) % 4)
                    ).decode("utf-8", errors="ignore")
                except Exception:
                    continue

                # Patterns to find a 6-digit code (most specific first)
                for pat in [
                    r"<h1[^>]*>\s*(\d{6})\s*</h1>",
                    r"verification code to continue:\s*(\d{6})",
                    r"code:\s*(\d{6})",
                    r"continue:\s*(\d{6})",
                    r"\b(\d{6})\b",
                ]:
                    m = re.search(pat, body_html, re.IGNORECASE)
                    if m:
                        code = m.group(1)
                        print(f"   ✓ Verification code retrieved: {code}")
                        return code
        except Exception as e:
            print(f"   ⚠️  gws poll error: {e}")

        time.sleep(5)

    print("   ❌ Timeout waiting for verification email")
    return ""


def _try_google_oauth_login(page, email: str, password: str) -> bool:
    """
    Attempt automated Google OAuth login on ChatGPT.
    Flow: ChatGPT login -> Continue with Google -> email -> password -> redirect back.
    Returns True if we successfully submitted creds (session check happens outside).
    """
    print("   -> Looking for 'Log in' button...")
    page.wait_for_timeout(2000)

    # Step 1: Click "Log in" on chatgpt.com landing
    login_selectors = [
        'button[data-testid="login-button"]',
        'a[data-testid="login-button"]',
        'button:has-text("Log in")',
        'button:has-text("ログイン")',
        'a:has-text("Log in")',
        'a:has-text("ログイン")',
    ]
    clicked_login = False
    for sel in login_selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0 and loc.first.is_visible():
                loc.first.click()
                clicked_login = True
                print(f"   ✓ Clicked login: {sel}")
                break
        except Exception:
            continue
    if not clicked_login:
        print("   ⚠️  'Log in' button not found, maybe already on login page")
    page.wait_for_timeout(3000)

    # Step 2: Either direct email/password flow (Auth0) OR "Continue with Google"
    print("   -> Checking auth page...")
    # Wait for auth page to load (auth.openai.com or similar)
    try:
        page.wait_for_load_state("domcontentloaded", timeout=30000)
    except Exception:
        pass
    page.wait_for_timeout(3000)
    print(f"   Current URL: {page.url}")

    # Check if Auth0 direct login page with email input is present
    direct_email_input = None
    for sel in ['input[name="username"]', 'input[type="email"]',
                'input[id="email-input"]', 'input[placeholder*="mail"]']:
        try:
            loc = page.locator(sel)
            if loc.count() > 0 and loc.first.is_visible():
                direct_email_input = loc.first
                print(f"   ✓ Found direct email input: {sel}")
                break
        except Exception:
            continue

    google_selectors = [
        'button[name="provider"][value="google"]',
        'button[data-provider="google"]',
        'button:has-text("Continue with Google")',
        'button:has-text("Google で続ける")',
        'button:has-text("Googleで続ける")',
        'button:has-text("Google")',
        'a:has-text("Continue with Google")',
        'a:has-text("Google")',
        '[aria-label*="Google"]',
    ]

    # Prefer direct email/password if email input is visible
    if direct_email_input:
        print("   -> Using direct Auth0 email/password flow")
        direct_email_input.fill(email)
        print(f"   ✓ Email entered: {email[:3]}***")
        page.wait_for_timeout(500)
        for sel in ['button[type="submit"]', 'button:has-text("Continue")',
                    'button:has-text("続ける")', 'button:has-text("Next")']:
            try:
                btn = page.locator(sel)
                if btn.count() > 0 and btn.first.is_visible():
                    btn.first.click()
                    print(f"   ✓ Clicked continue: {sel}")
                    break
            except Exception:
                continue
        # After email submit, we might land on:
        #   (a) password input page (if password set)
        #   (b) email-verification page (Gmail code flow)
        page.wait_for_timeout(4000)
        print(f"   Post-email URL: {page.url}")
        email_send_time = time.time()

        # If on email-verification page, fetch code from Gmail via gws and enter it
        if "email-verification" in page.url or "verify" in page.url.lower():
            print("   -> On email-verification page, fetching code from Gmail...")
            code = _fetch_verification_code_via_gws(email_send_time, timeout=120)
            if not code:
                print("   ❌ Could not retrieve verification code")
                try:
                    from pathlib import Path as _P
                    shot = _P(__file__).parent.parent / "data" / "verify_debug.png"
                    page.screenshot(path=str(shot), full_page=True)
                    print(f"   Screenshot: {shot}")
                except Exception:
                    pass
                return False

            # Find and fill code input
            code_input = None
            for sel in ['input[name="code"]', 'input[type="text"]',
                        'input[autocomplete="one-time-code"]',
                        'input[inputmode="numeric"]', 'input']:
                try:
                    loc = page.locator(sel)
                    if loc.count() > 0 and loc.first.is_visible():
                        code_input = loc.first
                        print(f"   ✓ Found code input: {sel}")
                        break
                except Exception:
                    continue
            if not code_input:
                print("   ❌ Code input field not found")
                return False

            code_input.click()
            code_input.fill(code)
            print(f"   ✓ Code entered: {code}")
            page.wait_for_timeout(800)

            # Click 続行/Continue
            for sel in ['button[type="submit"]', 'button:has-text("続行")',
                        'button:has-text("Continue")']:
                try:
                    btn = page.locator(sel)
                    if btn.count() > 0 and btn.first.is_visible():
                        btn.first.click()
                        print(f"   ✓ Submitted code: {sel}")
                        break
                except Exception:
                    continue

            print("   -> Waiting for redirect back to ChatGPT...")
            try:
                page.wait_for_url(re.compile(r"chatgpt\.com"), timeout=60000)
                page.wait_for_timeout(3000)
                return True
            except Exception:
                print("   ⚠️  Did not redirect after code entry")
                try:
                    from pathlib import Path as _P
                    shot = _P(__file__).parent.parent / "data" / "after_code_debug.png"
                    page.screenshot(path=str(shot), full_page=True)
                    print(f"   Screenshot: {shot}")
                except Exception:
                    pass
                return False

        # Wait for password field
        try:
            page.wait_for_selector('input[type="password"]', timeout=20000, state="visible")
            page.wait_for_timeout(1500)
            pw_input = page.locator('input[type="password"]').first
            pw_input.fill(password)
            print("   ✓ Password entered")
            page.wait_for_timeout(500)
            for sel in ['button[type="submit"]', 'button:has-text("Continue")',
                        'button:has-text("続行")', 'button:has-text("Log in")',
                        'button:has-text("ログイン")']:
                try:
                    btn = page.locator(sel)
                    if btn.count() > 0 and btn.first.is_visible():
                        btn.first.click()
                        print("   ✓ Submitted password (direct flow)")
                        break
                except Exception:
                    continue
            print("   -> Waiting for redirect back to ChatGPT...")
            try:
                page.wait_for_url(re.compile(r"chatgpt\.com"), timeout=60000)
                page.wait_for_timeout(3000)
                return True
            except Exception:
                print("   ⚠️  Did not redirect (direct flow)")
                try:
                    from pathlib import Path as _P
                    shot = _P(__file__).parent.parent / "data" / "after_pw_debug.png"
                    page.screenshot(path=str(shot), full_page=True)
                    print(f"   Screenshot: {shot}")
                except Exception:
                    pass
                return False
        except Exception as e:
            print(f"   ⚠️  Password field not found in direct flow: {e}")
            print("      Trying Google OAuth fallback...")

    # Google OAuth flow
    print("   -> Looking for 'Continue with Google'...")
    clicked_google = False
    for sel in google_selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0 and loc.first.is_visible():
                loc.first.click()
                clicked_google = True
                print(f"   ✓ Clicked Google: {sel}")
                break
        except Exception:
            continue
    if not clicked_google:
        print("   ❌ 'Continue with Google' not found")
        # Save screenshot for debugging
        try:
            from pathlib import Path as _P
            shot = _P(__file__).parent.parent / "data" / "login_debug.png"
            page.screenshot(path=str(shot), full_page=True)
            print(f"   Screenshot saved: {shot}")
        except Exception:
            pass
        return False

    # Step 3: Google email input (possibly on new page/tab)
    print("   -> Waiting for Google email page...")
    try:
        page.wait_for_url(re.compile(r"accounts\.google\.com"), timeout=30000)
    except Exception:
        print("   ⚠️  Did not reach accounts.google.com in 30s")
    page.wait_for_timeout(2000)

    try:
        page.wait_for_selector('input[type="email"]', timeout=15000)
        email_input = page.locator('input[type="email"]').first
        email_input.fill(email)
        print(f"   ✓ Email entered: {email[:3]}***")
        page.wait_for_timeout(500)
        # Next
        for sel in ['#identifierNext button', 'button:has-text("Next")',
                    'button:has-text("次へ")']:
            try:
                btn = page.locator(sel)
                if btn.count() > 0 and btn.first.is_visible():
                    btn.first.click()
                    print(f"   ✓ Clicked Next: {sel}")
                    break
            except Exception:
                continue
    except Exception as e:
        print(f"   ❌ Email step failed: {e}")
        return False

    # Step 4: Google password input
    print("   -> Waiting for password field...")
    try:
        page.wait_for_selector('input[type="password"]', timeout=20000, state="visible")
        page.wait_for_timeout(1500)
        pw_input = page.locator('input[type="password"]').first
        pw_input.fill(password)
        print("   ✓ Password entered")
        page.wait_for_timeout(500)
        for sel in ['#passwordNext button', 'button:has-text("Next")',
                    'button:has-text("次へ")']:
            try:
                btn = page.locator(sel)
                if btn.count() > 0 and btn.first.is_visible():
                    btn.first.click()
                    print(f"   ✓ Submitted password")
                    break
            except Exception:
                continue
    except Exception as e:
        print(f"   ❌ Password step failed: {e}")
        print("      Google may have blocked automated login.")
        return False

    print("   -> Waiting for redirect back to ChatGPT...")
    try:
        page.wait_for_url(re.compile(r"chatgpt\.com"), timeout=60000)
        page.wait_for_timeout(3000)
        return True
    except Exception:
        print("   ⚠️  Did not redirect back within 60s")
        return False


def setup_auth(timeout_minutes: int = 10, auto_login: bool = False):
    ensure_data_dir()

    print("🔐 Starting ChatGPT authentication...")
    print(f"   Timeout: {timeout_minutes} minutes")
    print(f"   Auto-login: {auto_login}")

    email = os.environ.get("CHATGPT_EMAIL", "")
    password = os.environ.get("CHATGPT_PASSWORD", "")

    if auto_login and (not email or not password):
        print("❌ --auto-login requires CHATGPT_EMAIL and CHATGPT_PASSWORD env vars")
        return False

    playwright = None
    context = None

    try:
        playwright = sync_playwright().start()

        # auto_login mode: still show browser so user can handle challenges
        print("🌐 Opening browser (visible)...")
        context = BrowserFactory.launch_persistent_context(
            playwright,
            headless=False,
        )

        page = context.pages[0] if context.pages else context.new_page()

        print("   -> Navigating to ChatGPT...")
        page.goto(CHATGPT_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)

        # Already logged in?
        cookies = context.cookies()
        if _has_session_cookie(cookies):
            print("  ✅ Already authenticated!")
            _save_auth_state(context, page)
            context.close()
            playwright.stop()
            return True

        if auto_login:
            ok = _try_google_oauth_login(page, email, password)
            if not ok:
                print("  ⚠️  Auto-login flow did not complete cleanly.")
                print("      Falling back to manual wait...")

        print()
        if auto_login:
            print("  👤 Waiting for session cookie (auto-login in progress)...")
        else:
            print("  👤 Please log in to ChatGPT in the browser window...")
        print(f"  ⏱️  Waiting up to {timeout_minutes} minutes...")
        print("     (Cloudflare challenges may appear - solve manually)")
        print()

        # Wait until we have a session cookie
        timeout_seconds = timeout_minutes * 60
        start = time.time()
        authenticated = False

        while time.time() - start < timeout_seconds:
            try:
                cookies = context.cookies()
                if _has_session_cookie(cookies):
                    authenticated = True
                    break
            except Exception:
                pass
            page.wait_for_timeout(2000)

        if not authenticated:
            print(f"  ⏱️  Timeout after {timeout_minutes} minutes")
            context.close()
            playwright.stop()
            return False

        print("  ✅ Login detected!")
        page.wait_for_timeout(3000)

        cookies = context.cookies()
        session_cookies = [
            c for c in cookies
            if c["name"].startswith("__Secure-next-auth.session-token")
        ]
        print(f"     Session cookies: {len(session_cookies)}")
        print(f"     Total cookies: {len(cookies)}")

        _save_auth_state(context, page)
        context.close()
        playwright.stop()
        return True

    except KeyboardInterrupt:
        print("  ⚠️  Cancelled by user")
        if context:
            context.close()
        if playwright:
            playwright.stop()
        return False

    except Exception as e:
        print(f"  ❌ Authentication failed: {e}")
        if context:
            context.close()
        if playwright:
            playwright.stop()
        return False


def _save_auth_state(context, page):
    try:
        context.storage_state(path=str(STATE_FILE))
        print("  -> Session saved")

        user_email = "Unknown"
        try:
            # Best-effort email extraction (selector may vary)
            email_selectors = [
                'div[class*="text-token-text-secondary"]',
                'button[aria-label*="account"]',
            ]
            for sel in email_selectors:
                if page.locator(sel).count() > 0:
                    text = page.locator(sel).first.text_content() or ""
                    if "@" in text:
                        user_email = text.strip()
                        break
        except Exception:
            pass

        auth_data = {
            "authenticated": True,
            "email": user_email,
            "auth_date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "profile_dir": str(BROWSER_PROFILE_DIR),
        }
        with open(AUTH_INFO_FILE, "w", encoding="utf-8") as f:
            json.dump(auth_data, f, indent=2, ensure_ascii=False)
        print("  -> Auth info saved")

    except Exception as e:
        print(f"  ⚠️  Could not save state: {e}")


def clear_auth():
    try:
        removed = []
        if AUTH_INFO_FILE.exists():
            AUTH_INFO_FILE.unlink()
            removed.append("auth_info.json")
        if STATE_FILE.exists():
            STATE_FILE.unlink()
            removed.append("state.json")
        if BROWSER_PROFILE_DIR.exists():
            import shutil
            shutil.rmtree(BROWSER_PROFILE_DIR)
            BROWSER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
            removed.append("browser profile")

        if removed:
            print("✓ Cleared:")
            for r in removed:
                print(f"  - {r}")
        else:
            print("  No auth data found")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="ChatGPT auth manager")
    parser.add_argument("action", choices=["setup", "status", "clear"])
    parser.add_argument("--timeout", type=int, default=10,
                        help="Login timeout in minutes (default: 10)")
    parser.add_argument("--auto-login", action="store_true",
                        help="Auto-login via Google OAuth using CHATGPT_EMAIL/CHATGPT_PASSWORD env vars")
    args = parser.parse_args()

    if args.action == "setup":
        return 0 if setup_auth(args.timeout, auto_login=args.auto_login) else 1
    if args.action == "status":
        return 0 if check_status() else 1
    if args.action == "clear":
        return 0 if clear_auth() else 1


if __name__ == "__main__":
    sys.exit(main())
