"""Urban Company Play Store reviews, sampled EVENLY BY STAR so complaints and praise are both well covered.
The app's real rating mix is saved too (data/raw/play_store_meta.json) so theme shares can be reweighted later
(this is how the engine corrects for the over-representation of bad experiences).

Run: python collect/play_store.py [per_star]          default 3000 newest reviews per star rating
     python collect/play_store.py 400 com.other.app other_name urban   (competitor app: keep only reviews mentioning a word)
"""
import json
import sys
import time

from google_play_scraper import Sort, app, reviews

from common import RAW, save

PER_STAR = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
APP = sys.argv[2] if len(sys.argv) > 2 else "com.urbanclap.urbanclap"
NAME = sys.argv[3] if len(sys.argv) > 3 else "play_store"
MUST_MENTION = sys.argv[4].lower() if len(sys.argv) > 4 else ""     # e.g. "urban" for competitor apps

info = app(APP, lang="en", country="in")
meta = {"app": APP, "title": info["title"], "score": info["score"], "ratings": info.get("ratings"),
        "reviews": info.get("reviews"), "histogram": info.get("histogram"), "per_star_target": PER_STAR,
        "collected_on": time.strftime("%Y-%m-%d")}
print(f"{info['title']}: {info['score']:.2f} stars, histogram 1-5 = {info.get('histogram')}", flush=True)

rows, seen = [], set()
for star in (1, 2, 3, 4, 5):
    token, got, kept = None, 0, 0
    while got < PER_STAR:
        try:
            batch, token = reviews(APP, lang="en", country="in", sort=Sort.NEWEST, filter_score_with=star,
                                   count=min(200, PER_STAR - got), continuation_token=token)
        except Exception as e:                       # transient network error: wait and retry once
            print(f"  retry after error: {str(e)[:80]}", flush=True)
            time.sleep(5)
            continue
        if not batch:
            break
        got += len(batch)
        for r in batch:
            text = r.get("content") or ""
            if r["reviewId"] in seen or (MUST_MENTION and MUST_MENTION not in text.lower()):
                continue
            seen.add(r["reviewId"])
            kept += 1
            rows.append({
                "source": NAME, "item_id": r["reviewId"],
                "date": r["at"].date().isoformat() if r.get("at") else "",
                "url": f"https://play.google.com/store/apps/details?id={APP}",
                "rating": r.get("score"), "context": info["title"], "text": text,
            })
        if token is None or token.token is None:
            break
        time.sleep(0.3)
    dates = sorted(r["date"] for r in rows if r["rating"] == star and r["date"])
    span = f"{dates[0]} to {dates[-1]}" if dates else "-"
    meta[f"star_{star}"] = {"fetched": got, "kept": kept, "date_span": span}
    print(f"  {star} star: fetched {got}, kept {kept} ({span})", flush=True)

save(rows, NAME)
(RAW / f"{NAME}_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
