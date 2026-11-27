"""Step 3 (clean): combine raw CSVs -> strip personal data -> dedupe -> drop short -> keep relevant.

Relevance depends on the source:
  - UC reviews / complaints / competitor reviews mentioning UC / UC filings: about the customer experience already,
    so only very short or partner-side items are dropped.
  - YouTube on UC videos: must talk about the service or booking (drops IPO/stock talk and "how do I join" comments).
  - YouTube on general home-service videos: must talk about getting a home service done (who to call, cost, trust,
    maid/AC/plumber/salon...). This is the lens on people who use something other than UC.
Output: data/filtered_data.csv (personal data stripped) and data/source_counts.csv (for the Evidence Log).
Run: python clean_filter.py
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data"

# ---------------------------------------------------------------- personal data
PII = [
    (re.compile(r"https?://\S+|www\.\S+"), "[URL]"),
    (re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)*"), "[EMAIL/UPI]"),
    (re.compile(r"(?<!\w)(\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\w)"), "[PHONE]"),
    (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "[PAN]"),
    (re.compile(r"\b[A-Z]{2,4}[-\s]?\d{6,}\b"), "[ORDER-ID]"),
    (re.compile(r"\b\d{7,18}\b"), "[NUMBER]"),
    (re.compile(r"\b(flat|house|plot|tower|block|apartment|apt)\s*(no\.?|number|#)?\s*[\w/-]*\d[\w/-]*", re.I), "[ADDRESS]"),
    (re.compile(r"(?<!\w)@[\w.]{2,}"), "[USER]"),
    # only an actual name after "my name is" (case-sensitive capitalised words): "I am very happy" must survive
    (re.compile(r"\b((?i:my name is|myself))\s+((?i:mr|mrs|ms|dr)\.?\s*)?[A-Z][a-z]+(\s[A-Z][a-z]+)?"), r"\1 [NAME]"),
]


def strip_pii(t: str) -> str:
    for rx, rep in PII:
        t = rx.sub(rep, t)
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- relevance
SERVICE = re.compile(
    r"servic|clean|maid|\bbai\b|house ?help|help(er)?\b|\bac\b|a\.c\.|air ?condition|plumb|electric|carpent|pest|"
    r"cockroach|termite|salon|parlou?r|facial|wax|massage|spa\b|hair ?cut|beautician|groom|technician|mechanic|"
    r"repair|book(ed|ing)?\b|appointment|slot|professional|visit|came|arriv|charg|price|rate|cost|rupee|₹|\brs\.?\b|"
    r"warranty|refund|instahelp|insta help|deep clean|sofa|kitchen|bathroom|washroom|chimney|water purifier|\bro\b|"
    r"fridge|washing machine|paint|ghar|safai|mistri|kaarigar|kaam wali|kamwali|सफाई|सर्विस|मिस्त्री|कारीगर|बाई",
    re.I)
INVESTOR = re.compile(r"\bipo\b|\bgmp\b|allot|listing (gain|price|day)|share price|stock|\bnse\b|\bbse\b|"
                      r"invest(ed|ing|or|ment)? in (urban|uc)|portfolio|target price|valuation", re.I)
PARTNER = re.compile(r"how (to|can i|do i) (join|apply|register|work)|join (urban|uc)|i (work|worked) (as|for|in|with) "
                     r"(urban|uc|a partner)|as a (uc )?partner|my (earnings|payout|commission)|joining fee|"
                     r"\bid (kaise|banaye|banana)|kaise jud|registration fee|job chahiye|kaam chahiye|vacancy|"
                     r"(beautician|technician) (job|ki job)|kitna kamate|kamai", re.I)
MIN_CHARS, MIN_WORDS = 30, 6


def is_relevant(source: str, text: str) -> bool:
    if PARTNER.search(text):
        return False
    if source == "youtube_uc":
        return bool(SERVICE.search(text)) and not INVESTOR.search(text)
    if source == "youtube_general":
        return bool(SERVICE.search(text)) and not INVESTOR.search(text)
    return True        # UC reviews, complaints, competitor reviews mentioning UC, UC filings


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9ऀ-ॿ]+", "", t.lower())


# ---------------------------------------------------------------- run
frames = [pd.read_csv(p, dtype=str, keep_default_na=False) for p in sorted(RAW.glob("*.csv"))]
df = pd.concat(frames, ignore_index=True)
df.loc[df["source"].str.startswith("comp_"), "source"] = "competitor_apps"     # one source, app kept in context
counts = df.groupby("source").size().rename("raw").to_frame()

df["text"] = df["text"].map(strip_pii)
df["context"] = df["context"].map(strip_pii)
df = df[df["text"].str.len() > 0]

df["_n"] = df["text"].map(norm)
df = df.drop_duplicates("_n")
counts["after_dedupe"] = df.groupby("source").size()

df = df[(df["text"].str.len() >= MIN_CHARS) & (df["text"].str.split().str.len() >= MIN_WORDS)]
counts["after_length"] = df.groupby("source").size()

df = df[[is_relevant(s, t) for s, t in zip(df["source"], df["text"])]]
counts["relevant"] = df.groupby("source").size()

df = df.drop(columns="_n").reset_index(drop=True)
PREFIX = {"play_store": "PS", "app_store": "AS", "consumercomplaints": "CC", "youtube_uc": "YU",
          "youtube_general": "YG", "competitor_apps": "CA", "uc_filings": "UF"}
df.insert(0, "uid", [f"{PREFIX.get(s, 'XX')}_{i:05d}" for i, s in enumerate(df["source"])])
df.to_csv(OUT / "filtered_data.csv", index=False, encoding="utf-8")

counts = counts.fillna(0).astype(int)
counts.loc["TOTAL"] = counts.sum()
counts.to_csv(OUT / "source_counts.csv")
print(counts.to_string())
print(f"\nSaved {len(df)} rows -> data/filtered_data.csv")
