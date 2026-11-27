"""Opens the hosted Discovery Engine in a real (headless) browser so Streamlit Community Cloud counts a visit.

Community Cloud puts an app to sleep after 12 hours without traffic, and a sleeping app makes the visitor click
"Yes, get this app back up!" and wait. Run every 4 hours by .github/workflows/keep-awake.yml; if the app is already
asleep, this clicks that button and waits until the dashboard shows its headline.
"""
import os
import re
import sys

from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "").strip()
MARK = "Why customers don"          # start of the dashboard headline (before the apostrophe)

if not URL.startswith(("https://", "http://")):
    print("APP_URL is not set yet: nothing to do.")
    sys.exit(0)

with sync_playwright() as p:
    channel = os.environ.get("BROWSER_CHANNEL")        # e.g. "msedge" for a local test; default = bundled Chromium
    browser = p.chromium.launch(channel=channel) if channel else p.chromium.launch()
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=90_000)
    page.wait_for_timeout(8_000)
    wake = page.get_by_role("button", name=re.compile("get this app back up", re.I))
    if wake.count():
        print("The app was asleep: waking it.")
        wake.first.click()
    for _ in range(36):                                 # up to ~3 minutes; the app renders inside an iframe
        if any(MARK in (f.content() or "") for f in page.frames):
            print("The app is up.")
            break
        page.wait_for_timeout(5_000)
    else:
        print("The app did not show its headline within 3 minutes.")
        browser.close()
        sys.exit(1)
    browser.close()
