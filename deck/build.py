"""Builds the deck: one PNG per slide (png/), NL_UrbanCompany.pdf, and automatic layout checks.
Checks, per slide: no text under 19 px (14 pt on a 1280x720 page), nothing outside the slide, nothing running into the
"so what" bar, and no text overflowing its box. Usage: python build.py [--no-pdf]"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
URL = (HERE / "slides.html").as_uri()
CHECK = r"""
() => {
  const out = [];
  document.querySelectorAll('.slide').forEach(s => {
    const id = s.id, sr = s.getBoundingClientRect();
    const sw = s.querySelector('.sowhat'), swTop = sw ? sw.getBoundingClientRect().top : sr.bottom;
    s.querySelectorAll('*').forEach(el => {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) return;
      const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      const name = (el.className || el.tagName) + ': ' + (el.textContent || '').trim().slice(0, 40);
      if (hasText && parseFloat(cs.fontSize) < 19) out.push([id, 'font ' + cs.fontSize, name]);
      if (r.right > sr.right + 1 || r.left < sr.left - 1 || r.bottom > sr.bottom + 1) out.push([id, 'outside slide', name]);
      if (!el.closest('.sowhat') && !el.closest('.foot') && r.bottom > swTop - 4 && r.top < swTop) out.push([id, 'hits so-what bar', name]);
      if (hasText && el.scrollWidth > el.clientWidth + 2 && cs.overflow !== 'visible') out.push([id, 'text overflows box', name]);
    });
  });
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto(URL, wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(600)
    if not pg.evaluate("document.fonts.check('800 33px Inter') && document.fonts.check('400 19px Inter')"):
        print("WARNING: Inter did not load")
    problems = pg.evaluate(CHECK)
    n = pg.locator(".slide").count()
    (HERE / "png").mkdir(exist_ok=True)
    for i in range(1, n + 1):
        pg.locator(f"#s{i}").screenshot(path=str(HERE / "png" / f"s{i}.png"))
    if "--no-pdf" not in sys.argv:
        pg.emulate_media(media="print")
        pg.pdf(path=str(HERE / "NL_UrbanCompany.pdf"), width="1280px", height="720px", print_background=True,
               margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
    b.close()

seen = set()
for sid, kind, name in problems:
    if (sid, kind, name) in seen:
        continue
    seen.add((sid, kind, name))
    print(f"{sid:>4}  {kind:<20} {name}")
print(f"{n} slides, {len(seen)} layout problems")
pdf = HERE / "NL_UrbanCompany.pdf"
if pdf.exists():
    print(f"PDF: {pdf.stat().st_size / 1e6:.2f} MB")
