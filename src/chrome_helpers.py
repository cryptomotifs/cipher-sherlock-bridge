"""Chrome-direct helpers. Preferred over Playwright. See memory:
feedback_chrome_direct_tooling.md for full rationale.

Three modes:

1. attach_live()       — attach to user's running Chrome at localhost:9222.
                         Requires user to have launched Chrome with
                         `--remote-debugging-port=9222`. Full Gmail session.

2. launch_undetected() — launch a fresh Chrome via undetected-chromedriver
                         pointing at a PROFILE COPY. Bypasses most CAPTCHAs.

3. launch_drission()   — DrissionPage launch. Good for scripted CDP workflows.

All three accept `user_data_dir` arg. The copy at Temp\agent-chrome-profile
has Superteam Earn session but LOCKED on Gmail (Chrome had Network/Cookies
open during copy).
"""
from pathlib import Path

PROFILE_COPY = r"C:\Users\s_amr\AppData\Local\Temp\agent-chrome-profile"
LIVE_PROFILE = r"C:\Users\s_amr\AppData\Local\Google\Chrome\User Data"
LIVE_DEBUG_URL = "http://127.0.0.1:9222"


def check_live_attach_available() -> bool:
    """Return True if user's Chrome is running with --remote-debugging-port=9222."""
    import urllib.request
    import json
    try:
        with urllib.request.urlopen(f"{LIVE_DEBUG_URL}/json/version", timeout=2) as r:
            _ = json.loads(r.read().decode())
        return True
    except Exception:
        return False


def attach_live_pychrome():
    """Attach via pychrome to user's running Chrome. Returns a new tab."""
    import pychrome
    browser = pychrome.Browser(url=LIVE_DEBUG_URL)
    tab = browser.new_tab()
    tab.start()
    tab.Page.enable()
    tab.DOM.enable()
    tab.Runtime.enable()
    return browser, tab


def attach_live_drission():
    """Attach via DrissionPage to user's running Chrome."""
    from DrissionPage import ChromiumPage, ChromiumOptions
    co = ChromiumOptions().set_local_port(9222)
    return ChromiumPage(co)


def launch_drission(user_data_dir: str = PROFILE_COPY, port: int = 9333, headless: bool = False):
    """Launch a new Chrome via DrissionPage using a profile copy."""
    from DrissionPage import ChromiumPage, ChromiumOptions
    co = (ChromiumOptions()
          .set_local_port(port)
          .set_user_data_path(user_data_dir)
          .set_argument("--no-first-run")
          .set_argument("--no-default-browser-check")
          .set_argument("--disable-blink-features=AutomationControlled"))
    if headless:
        co.headless()
    return ChromiumPage(co)


def launch_undetected(user_data_dir: str = PROFILE_COPY, headless: bool = False):
    """Launch undetected-chromedriver pointing at a profile copy.

    Best for sites that detect Playwright + reCAPTCHA v3 / hCaptcha.
    """
    import undetected_chromedriver as uc
    options = uc.ChromeOptions()
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    options.add_argument(f"--user-data-dir={user_data_dir}")
    if headless:
        options.add_argument("--headless=new")
    driver = uc.Chrome(options=options, version_main=None)
    return driver


def launch_command_for_user() -> str:
    """Print the one-line command the user should run ONCE to enable CDP attach."""
    chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not Path(chrome_exe).exists():
        alt = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        chrome_exe = alt if Path(alt).exists() else chrome_exe
    return (
        f'Close Chrome, then run:\n'
        f'  "{chrome_exe}" --remote-debugging-port=9222 --user-data-dir="{LIVE_PROFILE}"\n'
        f'Tools then attach via http://127.0.0.1:9222.'
    )


if __name__ == "__main__":
    import sys
    if check_live_attach_available():
        print("Live attach AVAILABLE at", LIVE_DEBUG_URL)
    else:
        print("Live attach NOT available.")
        print(launch_command_for_user())
