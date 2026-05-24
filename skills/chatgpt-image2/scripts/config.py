"""
Configuration for ChatGPT Image2 Generator
Centralized settings for browser automation and data storage
"""

from pathlib import Path

# Paths
SKILL_ROOT = Path(__file__).parent.parent
DATA_DIR = SKILL_ROOT / "data"
BROWSER_PROFILE_DIR = DATA_DIR / "browser_profile"
STATE_FILE = DATA_DIR / "state.json"
AUTH_INFO_FILE = DATA_DIR / "auth_info.json"
OUTPUT_DIR = SKILL_ROOT / "output"

# Browser settings
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

BROWSER_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
]

# URLs
CHATGPT_URL = "https://chatgpt.com/"
CHATGPT_NEW_CHAT_URL = "https://chatgpt.com/?model=gpt-4o"
CHATGPT_LOGIN_URL = "https://chatgpt.com/auth/login"

# Auth cookies that indicate a valid ChatGPT session
CHATGPT_AUTH_COOKIE_NAMES = [
    "__Secure-next-auth.session-token",
    "__Secure-next-auth.session-token.0",
    "__Secure-next-auth.session-token.1",
    "_puid",
    "cf_clearance",
]

# Timeouts (in seconds)
DEFAULT_TIMEOUT = 240
AUTH_TIMEOUT = 600  # 10 minutes for authentication

# Stealth settings
TYPING_WPM_MIN = 160
TYPING_WPM_MAX = 240
