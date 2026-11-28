"""Opens the hosted apps in a real (headless) browser so Streamlit Community Cloud counts a visit.

Community Cloud puts an app to sleep after 12 hours without traffic, and a sleeping app makes the visitor click
"Yes, get this app back up!" and wait. Run every 4 hours by .github/workflows/keep-awake.yml; for each app, if it's
asleep this clicks that button, then waits until the app shows its own headline.
Apps: APP_URL (the Discovery Engine) and MVP_URL (Ghar Fix). An unset URL is skipped.
"""
import os
import re
import sys

from playwright.sync_api import sync_playwright

APPS = [(os.environ.get("APP_URL", "").strip(), "Why customers don"),          # engine headline (before the ')
        (os.environ.get("MVP_URL", "").strip(), "What does your home need next")]  # Ghar Next's first screen
APPS = [(u, m) for u, m in APPS if u.startswith(("https://", "http://"))]

if not APPS:
    print("No app URL is set yet: nothing to do.")
    sys.exit(0)

failed = []
with sync_playwright() as p:
    channel = os.environ.get("BROWSER_CHANNEL")        # e.g. "msedge" for a local test; default = bundled Chromium
    browser = p.chromium.launch(channel=channel) if channel else p.chromium.launch()
    for url, mark in APPS:
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=90_000)
        page.wait_for_timeout(8_000)
        wake = page.get_by_role("button", name=re.compile("get this app back up", re.I))
        if wake.count():
            print(f"{url} was asleep: waking it.")
            wake.first.click()
        for _ in range(36):                             # up to ~3 minutes; the app renders inside an iframe
            # locators also look inside the app's custom component (an open shadow root), which page HTML doesn't show
            if any(f.get_by_text(mark).count() for f in page.frames):
                print(f"{url} is up.")
                break
            page.wait_for_timeout(5_000)
        else:
            print(f"{url} did not show its headline within 3 minutes.")
            failed.append(url)
        page.close()
    browser.close()
sys.exit(1 if failed else 0)
