"""YouTube comments, two lenses (official YouTube Data API; free quota 10,000 units/day, a search costs 100).

  youtube_uc       : customer-side Urban Company videos (reviews, first-time experiences, category videos)
  youtube_general  : home-service videos that are NOT about Urban Company: how people find, judge and choose
                     maids, AC mechanics, plumbers, salons at home. This is the "silent non-returner" lens:
                     people who never came back leave no UC review, but they do talk about what they use instead.

UC partner/job videos ("how to join", "income as a beautician") are dropped: they are about working for UC.
Run: python collect/youtube.py
"""
import re

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from common import env, save

LENSES = {
    "youtube_uc": {
        "queries": ["urban company review", "urban company deep cleaning review", "urban company salon at home review",
                    "urban company AC service review", "urban company bathroom cleaning experience",
                    "urban company pest control review", "urban company instahelp review",
                    "urban company honest review hindi"],
        "per_query": 5, "max_videos": 24, "pages": 3,
        "must": re.compile(r"urban\s*company|urbanclap|urban\s*clap|\bUC\b", re.I),
    },
    "youtube_general": {
        "queries": ["AC service at home cost india", "local AC mechanic vs company service",
                    "how to find a good maid india", "plumber electrician kaise dhundhe",
                    "salon at home vs parlour", "home deep cleaning service worth it india",
                    "house help problems bangalore", "home service apps vs local workers india"],
        "per_query": 4, "max_videos": 18, "pages": 2,
        "must": None,
    },
}
JOB_VIDEO = re.compile(r"\bjoin|job|income|earning|salary|kamai|naukri|vacanc|registration|partner|kaise\s+jud|"
                       r"how to work|beautician (life|income)|training centre|onboard", re.I)

yt = build("youtube", "v3", developerKey=env("YOUTUBE_API_KEY"), cache_discovery=False)

for name, cfg in LENSES.items():
    videos = {}
    for q in cfg["queries"]:
        res = yt.search().list(q=q, part="snippet", type="video", maxResults=cfg["per_query"] + 3, regionCode="IN",
                               order="relevance").execute()
        kept = 0
        for it in res["items"]:
            title = it["snippet"]["title"]
            if JOB_VIDEO.search(title):
                continue
            if cfg["must"] and not cfg["must"].search(title + " " + it["snippet"].get("description", "")):
                continue
            if it["id"]["videoId"] not in videos and kept < cfg["per_query"]:
                videos[it["id"]["videoId"]] = title
                kept += 1
    videos = dict(list(videos.items())[:cfg["max_videos"]])
    print(f"[{name}] {len(videos)} videos", flush=True)

    rows = []
    for vid, title in videos.items():
        token, n = None, 0
        for _ in range(cfg["pages"]):
            try:
                res = yt.commentThreads().list(videoId=vid, part="snippet", maxResults=100, order="relevance",
                                               textFormat="plainText", pageToken=token).execute()
            except HttpError as e:  # comments disabled etc.
                print(f"  skip {vid}: {e.status_code}")
                break
            for it in res["items"]:
                s = it["snippet"]["topLevelComment"]["snippet"]
                rows.append({"source": name, "item_id": it["id"], "date": s["publishedAt"][:10],
                             "url": f"https://www.youtube.com/watch?v={vid}", "rating": "",
                             "context": title, "text": s.get("textOriginal") or s.get("textDisplay", "")})
                n += 1
            token = res.get("nextPageToken")
            if not token:
                break
        print(f"  {n:4d} comments  {title[:70]}", flush=True)
    save(rows, name)
