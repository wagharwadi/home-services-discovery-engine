"""Screenshots of Ghar Next for the deck (run with the app served locally on :8621). Usage: python capture_mvp.py OUTDIR"""
import sys
from playwright.sync_api import sync_playwright

OUT = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1180, "height": 820}, device_scale_factor=2)
    pg.goto("http://localhost:8621/", wait_until="domcontentloaded", timeout=90_000)
    pg.get_by_text("What does your home need next").first.wait_for(timeout=60_000)
    pg.wait_for_timeout(1200)
    pg.locator(".bar").evaluate("e => e.style.display = 'none'")            # the fixed bottom bar would cover shots
    pg.locator(".phone").screenshot(path=f"{OUT}/mvp_phone.png")                 # 1: the new card after the job
    pg.locator('[data-anchor="ac"]').click(); pg.wait_for_timeout(400)
    pg.get_by_text("Home check", exact=True).first.click(); pg.wait_for_timeout(600)
    pg.locator('[data-home="own"]').click()
    for k, v in [("purifier", "6to12m"), ("chimney", "1to3m"), ("pest", "6to12m")]:
        pg.locator(f'[data-item="{k}"]').click(); pg.wait_for_timeout(200)
        pg.locator(f'[data-last="{k}:{v}"]').click(); pg.wait_for_timeout(200)
    pg.locator("textarea").fill("Kitchen mein cockroach dikh rahe hain")
    pg.locator('[data-go="plan"]').click()
    pg.get_by_text("Made your calendar file").wait_for(timeout=90_000)
    pg.wait_for_timeout(1800)
    pg.locator(".slide.active .trace").screenshot(path=f"{OUT}/mvp_trace.png")    # 3: the agent at work
    pg.get_by_text("Your 90 days", exact=True).first.click(); pg.wait_for_timeout(1500)
    pg.locator(".slide.active").evaluate("e => e.scrollIntoView()")
    pg.wait_for_timeout(500)
    box = pg.locator(".slide.active").bounding_box()
    pg.screenshot(path=f"{OUT}/mvp_plan.png", full_page=True,
                  clip={"x": box["x"] - 12, "y": box["y"], "width": box["width"] + 24, "height": 980})
    print("saved")
    b.close()
