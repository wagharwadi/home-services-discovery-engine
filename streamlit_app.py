"""Home Services Discovery Engine: public Streamlit app (step 6). Urban Company 90-day rebook case study.

Run locally:  streamlit run streamlit_app.py
Cloud: set GEMINI_API_KEY, GROQ_API_KEY, GEMINI_MODEL, GEMINI_QUALITY_MODEL, GROQ_MODEL as secrets / env vars.
Works at every stage: panels that need themes or the golden-set comparison say so until those files exist.
"""
import base64
import datetime
import html
import json
import math
import os
import re
import tempfile
from collections import Counter
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

os.environ.setdefault("LLM_MIN_GAP", "2")  # app traffic is light; batch scripts keep 6.5 s

import taxonomy as T  # noqa: E402
import step5_extract as X  # noqa: E402  (same prompt + validation as the batch engine)
from llm import ask_json  # noqa: E402

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SESSION_CAP, DAILY_CAP = 12, 250          # protect the free API quota
EVIDENCE_LOG_URL = os.getenv("EVIDENCE_LOG_URL", "https://home-services-discovery.streamlit.app/evidence_log?embed=true")
# colour-blind-safe: blue vs orange (big hue + lightness gap), never red-vs-green as the only signal
INK, MUTED, LINE, SOFT = "#1E2330", "#5F6673", "#E3E6EB", "#F5F6F8"
ACCENT, ACCENT_SOFT, BASE, HL = "#2F5BD3", "#EAF0FD", "#C9D3E6", "#D9822B"
FAIL = {k for k, v in T.REASONS.items() if v[1] == "F"}
QUIET = {k for k, v in T.REASONS.items() if v[1] in ("C", "W", "N")}
LEFT = {"wont_return", "switched_away"}
MIN_N = 30          # a segment needs this many items before it's compared (same rule as step5_analyze.py)
SOURCE_LABEL = {"play_store": "Play Store", "app_store": "App Store", "consumercomplaints": "consumercomplaints.in",
                "youtube_uc": "YouTube (UC videos)", "youtube_general": "YouTube (other home-service videos)",
                "competitor_apps": "Other apps' reviews", "uc_filings": "UC shareholder letters / calls"}
NODE_LABEL = {"N": "N · need comes up", "C": "C · UC comes to mind", "W": "W · UC wins vs alternatives",
              "F": "F · booking completes", "+": "+ · reason to come back", "X": "X · other"}
BRIEF_QUESTIONS = [
    "What do customers expect once a booking is complete?",
    "How do customers decide that a home service is needed, and when?",
    "Who or what do customers turn to when they need the same kind of service again, or a different one?",
    "How do customers describe why they did or did not book again, in their own words?",
    "What do customers do outside the app: local providers, neighbours, family, WhatsApp groups?",
    "What separates customers who return from customers who do not?",
    "How do these patterns differ by service category, city and household type?",
    "What unmet needs emerge consistently across conversations?",
]
pretty = lambda s: str(s).replace("_", " ")  # noqa: E731

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{--accent:#2F5BD3;--accent-soft:#EAF0FD;--hl:#D9822B;--ink:#1E2330;--muted:#5F6673;--line:#E3E6EB;--soft:#F5F6F8}
.stApp,.stApp p,.stApp li,.stApp label,.stApp input,.stApp textarea,.stApp button,.stApp h1,.stApp h2,.stApp h3,.stApp h4,
.stApp td,.stApp th{font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif !important}
.stApp{background:#FFFFFF;color:var(--ink)}
header[data-testid="stHeader"]{background:transparent;height:0}
[data-testid="stToolbar"],#MainMenu,footer{visibility:hidden}
[data-testid="stMainBlockContainer"],.block-container{max-width:1180px;padding-top:1rem}
.hs-nav{display:flex;align-items:center;justify-content:space-between;padding:4px 0 14px;border-bottom:1px solid var(--line)}
.hs-brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:20px;color:var(--ink);letter-spacing:-.01em}
.hs-mark{width:36px;height:36px;border-radius:10px;background:var(--accent-soft);display:grid;place-items:center}
.hs-chip{font-size:13px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:7px 14px;font-weight:500}
.hs-ticker{display:flex;flex-wrap:wrap;justify-content:center;gap:8px 28px;padding:16px 0 0}
.hs-tick{font-size:13px;color:var(--muted);font-weight:600;letter-spacing:.02em;white-space:nowrap}
.hs-tick b{color:var(--ink);font-weight:600;margin-left:8px}
.hs-hero{text-align:center;padding:6px 0 22px}
.hs-hero h1{font-size:clamp(36px,5.6vw,70px) !important;line-height:1.05 !important;font-weight:800 !important;color:var(--ink) !important;
  letter-spacing:-.035em;margin:10px 0 12px !important;padding:0 !important}
.hs-hero p{max-width:780px;margin:0 auto !important;color:var(--muted);font-size:17px;line-height:1.6}
.hs-pills{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:18px}
.hs-pill{border-radius:999px;padding:9px 16px;font-size:14px;font-weight:600;border:1px solid var(--line);color:var(--ink);
  display:inline-flex;align-items:center}
.hs-pill.case{padding:7px 16px}
.hs-logo{height:26px;width:auto;display:block}
.hs-markimg{width:36px;height:36px;display:block}
.hs-pill .l{color:var(--accent);font-weight:700;font-size:12px;letter-spacing:.06em;text-transform:uppercase;margin-right:8px}
.hs-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:8px 0 6px}
.hs-card{border:1px solid var(--line);border-radius:16px;padding:18px 18px 16px;background:#fff}
.hs-card .k{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.hs-card .k.hl{color:#A65A12}
.hs-card .v{font-size:32px;font-weight:700;color:var(--ink);margin:6px 0 4px;letter-spacing:-.02em}
.hs-card .d{font-size:14px;color:var(--muted);line-height:1.55}
[role="tablist"]{width:100%;gap:0 !important;border-bottom:1px solid var(--line)}
[role="tablist"] [data-testid="stTab"]{flex:1 1 0 !important;justify-content:center !important;padding:14px 4px !important}
[data-testid="stTab"] p{font-size:16px !important;font-weight:500 !important;color:var(--muted)}
[data-testid="stTab"][aria-selected="true"] p{color:var(--ink) !important;font-weight:600 !important}
.stApp h3{font-weight:700 !important;color:var(--ink);letter-spacing:-.015em}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:var(--muted) !important;font-size:13.5px !important;opacity:1 !important}
.stButton>button{border-radius:10px !important;padding:.55rem 1.4rem !important;font-weight:600 !important}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
.hs-quote{border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:12px;padding:12px 16px;margin:8px 0;background:#fff}
.hs-quote .t{font-size:15px;color:var(--ink);line-height:1.55}
.hs-meta{margin-top:8px;display:flex;flex-wrap:wrap;gap:6px}
.hs-meta span,.hs-meta a{font-size:12px;color:var(--muted);background:var(--soft);border-radius:999px;padding:3px 10px;text-decoration:none}
.hs-section{font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);margin:22px 0 -6px}
.hs-badge{display:inline-block;font-size:11.5px;font-weight:700;letter-spacing:.03em;text-transform:uppercase;border-radius:6px;padding:1px 7px;margin-right:4px}
.hs-badge.ok{background:#EAF0FD;color:#1E3F9E}.hs-badge.warn{background:#FCEBD9;color:#8A4B0F}
.hs-foot{margin-top:30px;padding:18px 0 8px;border-top:1px solid var(--line);color:var(--muted);font-size:13px;text-align:center;line-height:1.7}
@media (max-width:760px){.hs-chip{display:none}[data-testid="stTab"] p{font-size:13px !important;white-space:normal !important;text-align:center}}
</style>
"""

st.set_page_config(page_title="Home Services Discovery Engine", page_icon=":material/home_repair_service:", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------ data
def data_version() -> tuple:
    """Changes whenever a data file is added or updated, so the cache below refreshes after a push."""
    return tuple(sorted((p.name, int(p.stat().st_mtime)) for p in DATA.glob("*.*") if p.suffix in (".csv", ".json")))


@st.cache_data
def load(version: tuple = ()):  # noqa: ARG001  (only part of the cache key)
    items = pd.read_csv(DATA / "engine_items.csv", dtype=str, keep_default_na=False)
    for c in ["is_relevant", "quote_ok", "tagged", "core"]:
        items[c] = items[c].str.lower().eq("true")
    items["confidence"] = pd.to_numeric(items.confidence, errors="coerce")
    items["w"] = pd.to_numeric(items.w, errors="coerce").fillna(1.0)
    items["source_name"] = items.source.map(SOURCE_LABEL).fillna(items.source)
    counts = pd.read_csv(DATA / "source_counts.csv")
    opp = pd.read_csv(DATA / "opportunities.csv") if (DATA / "opportunities.csv").exists() else None
    gold = pd.read_csv(DATA / "golden_agreement.csv") if (DATA / "golden_agreement.csv").exists() else None
    themes = json.loads((DATA / "themes.json").read_text(encoding="utf-8")) if (DATA / "themes.json").exists() else None
    meta = json.loads((DATA / "raw" / "play_store_meta.json").read_text())
    return items, counts, opp, gold, themes, meta


items, counts, opp, gold, themes, meta = load(data_version())
cust = items[items.source != "uc_filings"]
tagged = cust[cust.tagged]
rel = tagged[tagged.is_relevant]                 # all relevant items: "Ask the data" searches these
core = rel[rel.core]                             # counts toward the metric (InstaHelp excluded): the Findings tab
filings = items[items.source == "uc_filings"]
themed = core[~core.theme.isin(["not_themed", "praise_or_no_signal"])]
seg_cov = pd.read_csv(DATA / "segment_coverage.csv") if (DATA / "segment_coverage.csv").exists() else None


def share(df, col, weighted=False):
    if df.empty:
        return pd.Series(dtype=float)
    if weighted:
        s = df.groupby(col).w.sum()
        return 100 * s / s.sum()
    return 100 * df[col].value_counts(normalize=True)


# ------------------------------------------------------------------ usage cap
def _usage_file():
    return Path(tempfile.gettempdir()) / "hs_engine_usage.json"


def can_call():
    if st.session_state.get("llm_calls", 0) >= SESSION_CAP:
        return False, f"You've used this session's {SESSION_CAP} AI calls (this keeps the free API quota alive). Reload later."
    try:
        u = json.loads(_usage_file().read_text())
    except Exception:
        u = {}
    if u.get(str(datetime.date.today()), 0) >= DAILY_CAP:
        return False, "Today's shared AI quota for this demo is used up. The dashboards still work."
    return True, ""


def count_call(n=1):
    st.session_state.llm_calls = st.session_state.get("llm_calls", 0) + n
    try:
        f = _usage_file()
        u = json.loads(f.read_text()) if f.exists() else {}
        k = str(datetime.date.today())
        f.write_text(json.dumps({k: u.get(k, 0) + n}))
    except Exception:
        pass


# ------------------------------------------------------------------ retrieval for "Ask the data"
STOP = set("""a an the and or of to in on for is are was were be been do does did i you we they it its this that with as at by
from what why how who when which there their them my me our your about into than then so if not no can will would should
could also more most some any all each per after before up out over just get got customer customers people service
services urban company uc book booking""".split())


def stem(w):
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def toks(s):
    return [stem(w) for w in re.findall(r"[a-z0-9ऀ-ॿ]+", s.lower()) if w not in STOP and len(w) > 1]


@st.cache_resource
def index():
    docs = rel.assign(doc=(rel.text + " " + rel.unmet_need + " " + rel.expectation_after_job + " " + rel.theme_name + " "
                           + rel.main_reason.map(pretty) + " " + rel.alternative.map(pretty) + " " + rel.category.map(pretty)))
    tf = [Counter(toks(d)) for d in docs.doc]
    dfreq = Counter(w for c in tf for w in c)
    idf = {w: math.log(len(tf) / (1 + k)) for w, k in dfreq.items()}
    return docs.reset_index(drop=True), tf, idf


def plan_query(q):
    theme_menu = "\n".join(f"- {t['id']}: {t['name']}" for t in themes["themes"]) if themes else "(none yet)"
    prompt = f"""Map this research question onto a tagged dataset of comments about booking home services in India
(mostly Urban Company). QUESTION: {q}

THEMES:
{theme_menu}
MAIN REASONS: {", ".join(T.REASONS)}
ALTERNATIVES USED: {", ".join(T.ALTERNATIVES)}
CATEGORIES: {", ".join(T.CATEGORIES)}
RETURN SIGNALS: {", ".join(T.RETURN_SIGNALS)}

Pick only the tags that directly help answer the question (fine to pick none of a type).
Also give 8-15 search keywords, including spelling variants and Hinglish words (e.g. plumber/plumbr, kaam wali).
Return JSON: {{"themes": [...max 4], "reasons": [...max 5], "alternatives": [...max 4], "categories": [...max 4],
"returns": [...max 3], "keywords": [...]}}"""
    res, _ = ask_json(prompt, system="You map questions to dataset filters. Output JSON only.")
    pick = lambda key, allowed, n: [x for x in res.get(key, []) if x in allowed][:n]  # noqa: E731
    return {"themes": pick("themes", {t["id"] for t in themes["themes"]} if themes else set(), 4),
            "reasons": pick("reasons", set(T.REASONS) - {"none", "other"}, 5),
            "alternatives": pick("alternatives", set(T.ALTERNATIVES) - {"none"}, 4),
            "categories": pick("categories", set(T.CATEGORIES) - {"unknown"}, 4),
            "returns": pick("returns", set(T.RETURN_SIGNALS) - {"unknown"}, 3),
            "keywords": [str(k) for k in res.get("keywords", [])][:15]}


def retrieve(q, plan, k=40, per_source=12):
    docs, tf, idf = index()
    qt = set(toks(" ".join(plan["keywords"] + [q])))
    docs = docs.assign(_score=[sum(min(c[w], 3) * idf.get(w, 0) for w in qt) for c in tf])
    mask = (docs.theme.isin(plan["themes"]) | docs.main_reason.isin(plan["reasons"])
            | docs.alternative.isin(plan["alternatives"]) | docs.return_signal.isin(plan["returns"]))
    if plan["categories"]:
        mask &= docs.category.isin(plan["categories"]) if (mask & docs.category.isin(plan["categories"])).sum() >= 10 else True
    pool = docs[mask] if mask.sum() >= 10 else docs[docs._score > 0]
    pool = pool.assign(_rank=pool._score + 2 * pool.confidence.fillna(0.5)).sort_values("_rank", ascending=False)
    picked = pool.groupby("source", group_keys=False).head(per_source).sort_values("_rank", ascending=False).head(k)
    return picked, pool


def dataset_stats(pool):
    lines = [f"Matching items in the full dataset: {len(pool)} of {len(rel)} relevant comments."]
    for col, label in [("theme_name", "theme"), ("main_reason", "main reason"), ("alternative", "alternative used"),
                       ("category", "category"), ("return_signal", "came back?"), ("source", "source")]:
        vc = pool[col].value_counts().head(6)
        lines.append(f"By {label}: " + ", ".join(f"{k} {v}" for k, v in vc.items()))
    return "\n".join(lines)


def quote_match(quote, texts, near=0.92):
    """'exact' | 'near-exact' (>=92% of characters match: typo/spacing fixes) | 'not found'."""
    from difflib import SequenceMatcher
    norm = lambda s: re.sub(r"[^a-z0-9ऀ-ॿ]", "", s.lower())  # noqa: E731
    qn = norm(quote)
    if not qn:
        return "exact"
    best = 0.0
    for t in texts:
        tn = norm(t)
        if qn in tn:
            return "exact"
        sm = SequenceMatcher(None, qn, tn, autojunk=False)
        best = max(best, sum(b.size for b in sm.get_matching_blocks() if b.size >= 4) / len(qn))
    return "near-exact" if best >= near else "not found"


UID_RX = r"[A-Z]{2}_\d{5}"


def clean_citations(text, valid):
    """Quality gate: keep only citations that point to items we actually gave the model."""
    removed = 0

    def fix(m):
        nonlocal removed
        ids = re.findall(UID_RX, m.group(1))
        good = [i for i in ids if i in valid]
        removed += len(ids) - len(good)
        return f"[{', '.join(good)}]" if good else ""
    if not re.search(UID_RX, text):
        return text, 0, []
    text = re.sub(r"\[([^\]]*" + UID_RX + r"[^\]]*)\]", fix, text)
    cited = [i for i in re.findall(UID_RX, text) if i in valid]
    return text, removed, list(dict.fromkeys(cited))


@st.cache_resource
def answer_cache(version: int = 1):
    return {"_version": version}


def ask_the_data(q):
    plan = plan_query(q)
    hits, pool = retrieve(q, plan)
    if len(hits) < 3:
        return {"answer": "", "hits": hits, "plan": plan, "strength": "none", "removed": 0, "provider": "", "calls": 1}
    ev = [{"id": r.uid, "source": SOURCE_LABEL.get(r.source, r.source), "rating": r.rating, "category": r.category,
           "main_reason": r.main_reason, "alternative": r.alternative, "came_back": r.return_signal, "text": r.text[:350]}
          for r in hits.itertuples()]
    prompt = f"""Answer the research question for a product team, using ONLY the material below
(public comments about booking home services in India, mostly Urban Company, tagged by an AI pipeline).

DATASET STATS (counts over ALL matching comments; use these for numbers):
{dataset_stats(pool)}

EVIDENCE ({len(ev)} sample comments; use these for examples and quotes):
{json.dumps(ev, ensure_ascii=False)}

Rules:
- Lead with the 2-4 most important patterns. Use the DATASET STATS for counts ("x of N").
- Cite evidence ids in square brackets after each claim, e.g. [PS_00072] or [PS_00072, YU_11842].
- Include 2-3 short EXACT quotes copied from the evidence, in double quotes.
- Remember public reviews over-represent complaints; say so if the answer leans on 1-2 star reviews.
- Say plainly what the data can NOT tell (e.g. household or city is rarely stated; people who never came back rarely post).
- Max 230 words, markdown bullets.

Return JSON: {{"answer": "markdown", "evidence_strength": "strong|moderate|weak"}}

QUESTION: {q}"""
    res, provider = ask_json(prompt, system="You are a careful user-research analyst. Output JSON only.")
    text, removed, cited = clean_citations(str(res.get("answer", "")), set(hits.uid))
    quotes = [m.group(1) or m.group(2) for m in re.finditer(r'"([^"]*)"|“([^”]*)”', text)]
    quotes = [qq for qq in quotes if len(qq.strip()) >= 15]
    fake = [qq for qq in quotes if quote_match(qq, hits.text) == "not found"]
    return {"answer": text, "hits": hits, "plan": plan, "pool_n": len(pool), "cited": cited, "removed": removed,
            "quotes": len(quotes), "fake_quotes": fake, "strength": res.get("evidence_strength", "?"),
            "provider": provider, "calls": 2}


# ------------------------------------------------------------------ live tagging ("Analyse new text")
def tag_texts(lines):
    src = [{"uid": f"NEW_{i:02d}", "source": "pasted", "rating": "", "title_or_context": "", "text": t[:1200]}
           for i, t in enumerate(lines)]
    prompt = X.INSTRUCTIONS.format(taxonomy=T.prompt_block(), items=json.dumps(src, ensure_ascii=False))
    res, provider = ask_json(prompt, system=X.SYSTEM)
    got = {str(x.get("uid")): x for x in res.get("items", []) if isinstance(x, dict)}
    rows = []
    for s in src:
        rec, fixes = X.clean(got.get(s["uid"], {}), s)
        rec.update(fixes=fixes, text=s["text"])
        rows.append(rec)
    return rows, provider


# ------------------------------------------------------------------ chart helpers
def bar(df, x, y, highlight=None, height=None, fmt=".0f", color=None):
    d = df.sort_values(x, ascending=False).copy()
    d["_c"] = "base" if highlight is None else d[y].isin(highlight if isinstance(highlight, (set, list)) else [highlight]).map({True: "hl", False: "base"})
    order = d[y].tolist()
    ch = alt.Chart(d).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X(f"{x}:Q", title=None, axis=alt.Axis(grid=False)),
        y=alt.Y(f"{y}:N", sort=order, title=None, axis=alt.Axis(labelLimit=340, labelOverlap=False, labelFontSize=12)),
        color=alt.Color("_c:N", scale=alt.Scale(domain=["base", "hl"], range=[color or BASE, HL]), legend=None),
        tooltip=[alt.Tooltip(f"{y}:N"), alt.Tooltip(f"{x}:Q", format=fmt)])
    text = ch.mark_text(align="left", dx=3, fontSize=12).encode(text=alt.Text(f"{x}:Q", format=fmt), color=alt.value(MUTED))
    return (ch + text).properties(height=height or max(130, 28 * len(d)))


def grouped(df, cat, series_col, val, order=None, height=None, colors=(BASE, ACCENT)):
    ch = alt.Chart(df).mark_bar(cornerRadiusEnd=2).encode(
        y=alt.Y(f"{cat}:N", sort=order, title=None, axis=alt.Axis(labelLimit=340, labelFontSize=12)),
        yOffset=f"{series_col}:N", x=alt.X(f"{val}:Q", title="% of items"),
        color=alt.Color(f"{series_col}:N", scale=alt.Scale(range=list(colors)), legend=alt.Legend(orient="top", title=None)),
        tooltip=[cat, series_col, alt.Tooltip(f"{val}:Q", format=".1f")])
    return ch.properties(height=height or max(160, 34 * df[cat].nunique()))


def style(ch):
    return (ch.configure(font="Inter").configure_view(strokeWidth=0)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, domainColor=LINE, tickColor=LINE, gridColor="#F0F2F5",
                            labelFontSize=12, titleFontSize=12, titleFontWeight=500)
            .configure_legend(labelColor=INK, labelFontSize=12, symbolType="circle"))


def show(ch):
    st.altair_chart(style(ch), width="stretch", theme=None)


def card(kicker, value, desc, hl=False):
    return (f'<div class="hs-card"><div class="k{" hl" if hl else ""}">{kicker}</div>'
            f'<div class="v">{value}</div><div class="d">{desc}</div></div>')


def quote_cards(df, n=6):
    df = df[df.quote_ok & (df.evidence_quote.str.len() > 15)].sort_values("confidence", ascending=False).head(n)
    if df.empty:
        st.caption("No verified quotes here yet.")
        return
    esc = html.escape                      # review text is untrusted: always escape before rendering as HTML
    cards = []
    for r in df.itertuples():
        stars = f"{r.rating}★" if r.rating else ""
        cards.append(
            f'<div class="hs-quote"><div class="t">“{esc(r.evidence_quote)}”</div><div class="hs-meta">'
            f'<span>{esc(SOURCE_LABEL.get(r.source, r.source))}</span>' + (f"<span>{stars}</span>" if stars else "")
            + f'<span>{esc(pretty(r.category))}</span><span>{esc(pretty(r.main_reason))}</span>'
            f'<a href="{esc(r.url, quote=True)}" target="_blank" rel="noopener noreferrer">source</a>'
            f'<span>{esc(r.uid)}</span></div></div>')
    st.markdown("".join(cards), unsafe_allow_html=True)


# ------------------------------------------------------------------ header
raw_total = int(counts[counts.source != "TOTAL"].raw.sum())
n_cust = len(cust)
pct_done = 100 * len(tagged) / max(1, n_cust)
ticks = [("RAW ITEMS", f"{raw_total:,}"), ("RELEVANT AFTER CLEANING", f"{len(items):,}"),
         ("AI-TAGGED", f"{len(tagged):,}" + ("" if pct_done > 99 else f" ({pct_done:.0f}%)")),
         ("SOURCES", "7"), ("THEMES", str(len(themes["themes"])) if themes else "pending"),
         ("QUOTES VERIFIED", f"{rel.quote_ok.mean() * 100:.0f}%" if len(rel) else "-")]
def img64(path: Path, cls: str, alt: str) -> str:
    return f'<img class="{cls}" alt="{alt}" src="data:image/png;base64,{base64.b64encode(path.read_bytes()).decode()}">'


logo_f, mark_f = ROOT / "assets" / "case_logo.png", ROOT / "assets" / "case_mark.png"   # the company being studied
case_html = img64(logo_f, "hs-logo", "Urban Company") if logo_f.exists() else "Urban Company"
house = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#2F5BD3" stroke-width="2.2" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>')
st.markdown(
    '<div class="hs-nav"><div class="hs-brand">'
    + (img64(mark_f, "hs-markimg", "Urban Company") if mark_f.exists() else f'<div class="hs-mark">{house}</div>')
    + 'Home Services Discovery Engine</div>'
    '<div class="hs-chip">Independent student research · not affiliated with Urban Company</div></div>'
    '<div class="hs-ticker">' + "".join(f'<span class="hs-tick">{k}<b>{v}</b></span>' for k, v in ticks) + '</div>'
    '<div class="hs-hero"><h1>Why customers don\'t book again</h1>'
    f'<p>An AI discovery engine over <b>{raw_total:,}</b> public reviews, complaints, comments and company filings about '
    'booking home services in India. It finds, quantifies and compares what separates customers who book another service '
    'within 90 days from those who don\'t, and corrects for who tends to post.</p>'
    f'<div class="hs-pills"><span class="hs-pill case"><span class="l">Case</span>{case_html}</span>'
    '<span class="hs-pill"><span class="l">Metric</span>Another booking within 90 days</span>'
    '<span class="hs-pill"><span class="l">Lens</span>Even when nothing went wrong</span></div></div>',
    unsafe_allow_html=True)
if pct_done < 99:
    st.info(f"AI tagging is still running: {len(tagged):,} of {n_cust:,} customer items tagged so far. Numbers below will move.")

tab1, tab2, tab3, tab4 = st.tabs(["Findings", "Ask the data", "Analyse new text", "How it works"])

# ================================================================== TAB 1: findings
with tab1:
    play = core[core.source == "play_store"]
    left = core[core.return_signal.isin(LEFT)]
    back = core[core.return_signal == "returned_or_regular"]
    fail_left = left.main_reason.isin(FAIL).mean() * 100 if len(left) else 0
    praise_w = share(play, "main_reason", weighted=True).get("trust_quality_convenience", 0)
    praise_raw = share(play, "main_reason").get("trust_quality_convenience", 0)
    quiet_n = int(left.main_reason.isin(QUIET).sum())
    st.markdown('<div class="hs-cards">'
                + card("Who posts", f"{fail_left:.0f}%", f"of the {len(left):,} people who say they won't return or switched "
                       "away blame a service failure. Public posts mostly capture what went wrong.")
                + card("Typical reviewer", f"{praise_w:.0f}%", f"of Play reviews are praise once star ratings are corrected "
                       f"to the real mix (vs {praise_raw:.0f}% in our star-balanced sample).")
                + card("Quiet leaks", f"{quiet_n}", "people leaving for reasons where nothing went wrong: UC didn't come to "
                       "mind, the local person or same professional won, someone else decides. Rare in public data, so "
                       "interviews dig here.", hl=True)
                + "</div>", unsafe_allow_html=True)
    st.caption(f"Findings use the {len(core):,} relevant items about core categories. {len(rel) - len(core):,} InstaHelp "
               "items are left out, because the metric only counts core-category bookings (they're still searchable in "
               "Ask the data).")

    st.markdown('<div class="hs-section">Bias correction</div>', unsafe_allow_html=True)
    st.subheader("Complaints are over-represented. Here's the correction")
    real = {str(i + 1): h / sum(meta["histogram"]) for i, h in enumerate(meta["histogram"])}
    st.caption("We collected Play reviews evenly by star (3,000 per star) so every reason is heard, then weight each "
               "review back to the real rating mix of all " + f"{meta['ratings']:,} UC ratings ("
               + ", ".join(f"{k}★ {v:.0%}" for k, v in real.items()) + ").")
    if len(play):
        raw_s, w_s = share(play, "main_reason"), share(play, "main_reason", weighted=True)
        top = (raw_s.add(w_s, fill_value=0)).sort_values(ascending=False).head(10).index
        d = pd.DataFrame({"Our sample (star-balanced)": raw_s, "Corrected to real star mix": w_s}).reindex(top).fillna(0)
        d = d.rename(index=pretty).reset_index(names="reason").melt("reason", var_name="view", value_name="pct")
        show(grouped(d, "reason", "view", "pct", order=[pretty(x) for x in top]))

    st.markdown('<div class="hs-section">Who comes back</div>', unsafe_allow_html=True)
    st.subheader("What separates people who come back from people who don't")
    a, b = st.columns([1.2, 1])
    with a:
        if len(back) and len(left):
            c = pd.DataFrame({"Came back / regular": share(back, "main_reason"),
                              "Won't return / switched": share(left, "main_reason")}).fillna(0)
            c = c[(c.max(axis=1) >= 1.5)].sort_values("Won't return / switched", ascending=False)
            d = c.rename(index=pretty).reset_index(names="reason").melt("reason", var_name="group", value_name="pct")
            show(grouped(d, "reason", "group", "pct", order=[pretty(x) for x in c.index], colors=(ACCENT, HL)))
            st.caption(f"Main reason given · {len(back):,} items say they came back or use UC regularly, "
                       f"{len(left):,} say they won't return or switched. Only where the text says so.")
    with b:
        st.markdown("**What they use instead** (when an alternative is named)")
        alt_df = core[~core.alternative.isin(["none", ""])]
        if len(alt_df):
            ad = alt_df.alternative.map(pretty).value_counts().rename_axis("alternative").reset_index(name="items")
            show(bar(ad, "items", "alternative", highlight={"same pro direct", "local provider", "referral network"}))
            st.caption(f"{len(alt_df):,} items name an alternative. Orange = the 'nothing went wrong' routes off the app.")

    st.markdown('<div class="hs-section">Splits</div>', unsafe_allow_html=True)
    st.subheader("How it differs by category, city, household and how they found UC")
    if seg_cov is not None:
        k1, k2 = st.columns([1.3, 1])
        with k1:
            cv = seg_cov[seg_cov.field.isin(["category", "need_trigger", "alternative", "city_tier", "household",
                                             "acquisition"])]
            show(bar(cv.assign(field=cv.field.map(pretty)), "known_%", "field", fmt=".1f",
                     highlight={"city tier", "household", "acquisition"}, height=190))
            st.caption("% of core-category relevant items where the post states it at all.")
        with k2:
            low = seg_cov.set_index("field")["known_%"]
            st.markdown(f"**Public posts rarely say who is writing.** City is stated in {low.get('city_tier', 0):.1f}% of "
                        f"items, household in {low.get('household', 0):.1f}% and how they found UC in "
                        f"{low.get('acquisition', 0):.1f}% (orange). So those three splits rest on few items and are "
                        f"shown only where a group has {MIN_N}+ items. The interview screener asks all three directly, "
                        "and the interviews test the differences seen here.")
    dim = st.radio("Split by", ["category", "city_tier", "household", "acquisition", "need_trigger", "stage"],
                   horizontal=True, format_func=pretty)
    by_theme = len(themed) > 0
    gcol = "theme_name" if by_theme else "main_reason"
    base = themed if by_theme else core[~core.main_reason.isin(["none", "other", "trust_quality_convenience"])]
    sub = base[~base[dim].isin(["unknown", "", "none"])]
    if dim == "city_tier":
        sub = sub[(sub.market != "international") & (sub[dim] != "international")]
    counts_ = sub[dim].value_counts()
    thin = ", ".join(f"{pretty(k)} (n={v})" for k, v in counts_[counts_ < MIN_N].items())
    sub = sub[sub[dim].isin(counts_[counts_ >= MIN_N].index)]
    if len(sub):
        hm = (pd.crosstab(sub[gcol], sub[dim], normalize="columns") * 100).round(0)
        hm = hm[hm.max(axis=1) >= 3]
        hd = hm.rename(index=pretty, columns=pretty).reset_index(names="reason").melt("reason", var_name="group", value_name="pct")
        ns = sub[dim].map(pretty).value_counts()
        hd["group"] = hd.group.map(lambda g: f"{g} (n={ns.get(g, 0)})")
        ch = alt.Chart(hd).mark_rect().encode(
            x=alt.X("group:N", title=None, axis=alt.Axis(labelAngle=-30, labelLimit=160)),
            y=alt.Y("reason:N", title=None, axis=alt.Axis(labelLimit=300)),
            color=alt.Color("pct:Q", scale=alt.Scale(range=["#F5F6F8", ACCENT]), legend=alt.Legend(title="% of column")),
            tooltip=["group", "reason", alt.Tooltip("pct:Q", format=".0f")])
        txt = ch.mark_text(fontSize=11).encode(text=alt.Text("pct:Q", format=".0f"),
                                               color=alt.condition("datum.pct > 45", alt.value("#FFFFFF"), alt.value(INK)))
        show((ch + txt).properties(height=max(220, 26 * hm.shape[0])))
        st.caption(f"{'Theme' if by_theme else 'Main reason'} by {pretty(dim)} · items that name a problem or gap "
                   f"(praise and no-signal left out) · each column sums to 100%. "
                   + (f"Not compared (under {MIN_N} items): {thin}." if thin else ""))
    else:
        st.caption(f"No {pretty(dim)} group has {MIN_N}+ items yet" + (f": {thin}." if thin else "."))

    st.markdown('<div class="hs-section">After the job</div>', unsafe_allow_html=True)
    st.subheader("What customers expected once the booking was complete")
    exp = core[core.expectation_after_job.str.len() > 0]
    e1, e2 = st.columns([1, 1.3])
    with e1:
        if len(exp):
            ed = exp.category.map(pretty).value_counts().head(8).rename_axis("category").reset_index(name="items")
            show(bar(ed, "items", "category"))
            st.caption(f"{len(exp):,} items say what they expected after the job ({100 * len(exp) / max(1, len(core)):.0f}% of relevant).")
    with e2:
        for e in exp.sort_values("confidence", ascending=False).expectation_after_job.drop_duplicates().head(10):
            st.markdown(f"- {e}")

    st.markdown('<div class="hs-section">Opportunities</div>', unsafe_allow_html=True)
    st.subheader("Ranked opportunities")
    if opp is None or themes is None:
        st.info("Themes are being reviewed by the researcher. The ranked opportunity table appears here once they're final.")
    else:
        st.caption("Score = Reach (half bias-corrected Play share, half share in the other customer sources) × Leverage "
                   "(how directly it blocks a 90-day return: C/W = 3, F = 2, N = 1) × Controllability (1–3: fixable from "
                   "the customer side without discounts, pricing or changing how professionals are paid or managed) × "
                   "Confidence (share of the 6 customer sources where the theme is ≥3% of items).")
        cols_ = ["rank", "name", "node", "items", "share_play_reweighted_%", "share_other_sources_%", "leverage",
                 "controllability", "confidence", "score"]
        cfg = {"name": st.column_config.TextColumn("Theme", width="large"), "rank": "Overall rank",
               "share_play_reweighted_%": "Play share, bias-corrected %", "share_other_sources_%": "Other sources %",
               "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=float(opp.score.max()),
                                                        format="%.2f")}
        ok_ = opp[opp.brief_ok.astype(str).str.lower().eq("true")] if "brief_ok" in opp else opp.iloc[0:0]
        rest = opp[~opp.index.isin(ok_.index)]
        st.markdown(f"**The brief allows {len(ok_)} of {len(opp)}:** nothing went wrong, and fixable from the customer "
                    "side. They are small in public data, which is the brief's second bias (people who quietly don't "
                    "come back leave no trace), so the interviews test them.")
        st.dataframe(ok_[cols_], hide_index=True, width="stretch", column_config=cfg)
        with st.expander(f"The other {len(rest)}: service failures or fixes the brief bans (bigger, shown as context)"):
            st.caption("The brief rules out 'bad experience' as the problem framing, and bans discounts, pricing changes "
                       "and changing how professionals are paid or managed. These themes are real and large, and people "
                       "who come back report them almost as often as people who leave.")
            st.dataframe(rest[cols_], hide_index=True, width="stretch", column_config=cfg)
        names = pd.concat([ok_, rest])[["theme", "name"]].values.tolist()
        sel = st.selectbox("Explore a theme", [n for _, n in names])
        tid = dict((n, t_) for t_, n in names)[sel]
        g = themed[themed.theme == tid]
        th = next(t_ for t_ in themes["themes"] if t_["id"] == tid)
        st.markdown(f"**{th['name']}**: {th['definition']}  \n{NODE_LABEL.get(th['node'], th['node'])} · "
                    f"controllability **{th.get('controllability')}** ({th.get('controllability_reason', '')})")
        if th.get("review_changes"):
            st.caption("Human review changes: " + " | ".join(th["review_changes"]))
        f1, f2 = st.columns(2)
        with f1:
            if len(g):
                show(bar(g.category.map(pretty).value_counts().head(8).rename_axis("category").reset_index(name="items"),
                         "items", "category"))
        with f2:
            if len(g):
                show(bar(g.source_name.value_counts().rename_axis("source").reset_index(name="items"), "items", "source"))
        quote_cards(g, 6)

    st.markdown('<div class="hs-section">The company\'s own view</div>', unsafe_allow_html=True)
    st.subheader("What UC's shareholder letters say about repeat customers")
    kw = st.text_input("Filter the filings", value="repeat")
    fl = filings[filings.text.str.contains(re.escape(kw), case=False)] if kw else filings
    for r in fl.head(6).itertuples():
        st.markdown(f"> {html.escape(r.text[:600])}{'…' if len(r.text) > 600 else ''}  \n<small>{html.escape(r.context)} · "
                    f"[source]({r.url})</small>", unsafe_allow_html=True)
    st.caption(f"{len(fl)} of {len(filings)} customer-related paragraphs from 5 public filings match. Company view, "
               "shown next to customer voice, never blended into it.")

# ================================================================== TAB 2: ask
with tab2:
    st.markdown("Ask a research question. The engine **retrieves** the most relevant of the "
                f"{len(rel):,} tagged comments and an LLM answers **only from them**, citing each claim. Two automatic "
                "checks run on every answer: citations must point to retrieved items, and quotes must exist word for word.")
    preset = st.selectbox("Pick a question from the brief, or write your own", ["(write my own)"] + BRIEF_QUESTIONS, index=4)
    q = st.text_input("Question", value="" if preset == "(write my own)" else preset, max_chars=300)
    out = None
    if st.button("Ask the data", type="primary", disabled=not q.strip()):
        cache, key = answer_cache(), q.strip().lower()
        if key in cache:
            out = cache[key]
        else:
            ok, why = can_call()
            if not ok:
                st.warning(why)
            else:
                with st.spinner("Retrieving evidence and drafting an answer…"):
                    try:
                        out = ask_the_data(q.strip())
                        count_call(out.get("calls", 2))
                        if out["answer"]:
                            cache[key] = out
                    except Exception as e:
                        st.error(f"The AI service is busy right now ({str(e)[:120]}). Please try again in a minute.")
    if out is not None:
        if not out["answer"]:
            st.warning("Not enough matching comments to answer this reliably. Try other words (e.g. 'local', 'same "
                       "person', 'warranty', 'AC').")
        else:
            badge = ('<span class="hs-badge ok">Passed</span> all citations verified' if not out["removed"]
                     else f'<span class="hs-badge warn">Check</span> {out["removed"]} unverifiable citation(s) removed')
            qb = (f'<span class="hs-badge ok">Passed</span> {out["quotes"]} quote(s) found in the comments' if not out["fake_quotes"]
                  else f'<span class="hs-badge warn">Check</span> {len(out["fake_quotes"])} of {out["quotes"]} quote(s) not found: treat as paraphrase')
            st.markdown(f"<small>**Quality check:** {badge} · {qb} · evidence: {out['strength']} · {out.get('pool_n', 0)} "
                        f"matching comments, {len(out['hits'])} sampled · {out['provider']}</small>", unsafe_allow_html=True)
            p = out["plan"]
            st.caption("Searched by the engine's tags → " + " · ".join(f"{k}: {', '.join(v)}" for k, v in p.items()
                                                                       if v and k != "keywords"))
            st.markdown(out["answer"])
            cited = out["hits"][out["hits"].uid.isin(out["cited"])]
            with st.expander(f"Cited comments ({len(cited)})"):
                for r in cited.itertuples():
                    st.markdown(f"**`{r.uid}`** · {SOURCE_LABEL.get(r.source, r.source)} {r.rating + '★' if r.rating else ''} "
                                f"· {pretty(r.main_reason)} · [source]({r.url})  \n{html.escape(r.text[:500])}")
    st.caption(f"AI calls this session: {st.session_state.get('llm_calls', 0)}/{SESSION_CAP}. Repeating a question is free (cached).")

# ================================================================== TAB 3: analyse new text
with tab3:
    st.markdown("Paste **new** comments (one per line, up to 8). They go through the **same prompt, label list and "
                "validation** the engine used on every item, live.")
    example = ("AC service was good but next time I just called the same technician directly, he gave his number\n"
               "Didn't know Urban Company also does plumbing, I always call our building plumber\n"
               "Professional came 2 hours late and then asked for extra money for the chemical")
    txt = st.text_area("Comments", value=example, height=140)
    lines = [l.strip() for l in txt.splitlines() if l.strip()][:8]
    rows = None
    if st.button("Tag these comments", type="primary", disabled=not lines):
        ok, why = can_call()
        if not ok:
            st.warning(why)
        else:
            with st.spinner("Tagging…"):
                try:
                    rows, provider = tag_texts(lines)
                    count_call(1)
                except Exception as e:
                    st.error(f"The AI service is busy right now ({str(e)[:120]}). Please try again in a minute.")
    if rows is not None:
        for r in rows:
            with st.container(border=True):
                st.markdown(f"**“{html.escape(r['text'][:300])}”**")
                if r["is_relevant"] != "yes":
                    st.markdown("**Not relevant**: not about a customer's own home-service experience")
                    continue
                g1, g2, g3, g4 = st.columns(4)
                g1.markdown(f"<small>Category</small><br>**{pretty(r['category'])}**", unsafe_allow_html=True)
                g2.markdown(f"<small>Main reason → tree</small><br>**{pretty(r['main_reason'])} → {r['node']}**", unsafe_allow_html=True)
                g3.markdown(f"<small>Uses instead</small><br>**{pretty(r['alternative'])}**", unsafe_allow_html=True)
                g4.markdown(f"<small>Came back?</small><br>**{pretty(r['return_signal'])}**", unsafe_allow_html=True)
                st.markdown(f"Unmet need: *{r['unmet_need'] or '–'}* · expected after the job: *{r['expectation_after_job'] or '–'}*  \n"
                            f"Evidence: “{html.escape(r['evidence_quote'])}” ({'found in text' if r['quote_ok'] else 'not found in text'}) "
                            f"· confidence {r['confidence']:.2f} · fixed values: {', '.join(r['fixes']) or 'none'}")
        st.caption(f"Tagged by {provider}. Checks: every value forced into the label list, evidence quote verified "
                   "against your text, metric-tree part derived from the main reason.")
        with st.expander("What the tags mean"):
            st.markdown("**Metric tree:** " + " · ".join(NODE_LABEL.values()))
            st.markdown("**Main reasons:** " + " · ".join(f"`{k}` {v[0]}" for k, v in T.REASONS.items()))

# ================================================================== TAB 4: how it works
with tab4:
    st.subheader("Pipeline")
    st.graphviz_chart(f"""
digraph G {{ rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#EAF0FD", color="#2F5BD3", fontcolor="#1E2330", fontname="Helvetica", fontsize=11];
 a [label="1. Collect (permitted sources)\\nPlay (even by star) · App Store\\ncomplaints · YouTube x2\\nother apps · UC filings\\n{raw_total:,} items"];
 b [label="2. Clean\\ndedupe · strip personal data\\nlength + relevance\\n{len(items):,} items"];
 c [label="3. Tag (Gemini)\\nfixed label list, JSON\\nbatches of 25\\nvalidated + quote check"];
 d [label="4. Themes\\nAI proposes\\nhuman review"];
 e [label="5. Bias-correct + compare\\nreweight to real star mix\\nreturners vs leavers"];
 f [label="6. Validate\\n24-item golden set\\nlabelled by hand"];
 g [label="Ranked opportunities\\n→ interviews", fillcolor="#FCEBD9", color="#D9822B"];
 edge [color="#9AA3B5"]; a->b->c->d->e->g; c->f; f->g [style=dashed]; }}""")

    st.subheader("Sources and volume")
    sc = counts.copy()
    sc["source"] = sc.source.map(SOURCE_LABEL).fillna(sc.source)
    sc = pd.concat([sc[sc.source != "TOTAL"], sc[sc.source == "TOTAL"]])
    st.dataframe(sc.rename(columns={"raw": "Raw", "after_dedupe": "After dedupe", "after_length": "After length filter",
                                    "relevant": "Relevant"}), hide_index=True, width="stretch")
    st.caption("Not used: Reddit (blocked without login; robots.txt disallows scraping) · Trustpilot and Quora (robots.txt "
               "disallows) · National Consumer Helpline dashboard (login) · Voxya (JavaScript-only) · X/Instagram (no free API).")

    st.subheader("How the two biases in the brief are handled")
    st.markdown("""1. **Public posts over-represent bad experiences.** Play reviews were collected **evenly by star** and then
**weighted back to the real rating mix** (86% of UC ratings are 5★). The Findings tab shows both. Complaint sites are reported
separately, never blended in.
2. **Customers who never come back leave no trace.** We added sources that **aren't UC reviews**: YouTube comments on
home-service videos not about UC, and other apps' reviews that mention UC. They show what people use *instead*. The
'nothing went wrong' reasons stay rare in public data, and the engine says so; the user interviews are designed to fill
exactly that gap.""")

    st.subheader("Validation: AI vs golden set")
    if gold is None:
        st.info("24 items were picked by keyword rules (no AI) and are being labelled by hand. The engine's answers for them "
                "are held back until the hand labels are saved, so the comparison is fair. Agreement appears here after that.")
    else:
        g = gold[gold.field != "main_reason_node"]
        key = g[g.field.isin(["is_relevant", "return_signal", "alternative", "main_reason"])]
        n_items = gold.uid.nunique()
        st.markdown(f"A person labelled **{n_items} items by hand** before the AI saw them. The AI agreed on "
                    f"**{int(g.match.sum())} of {len(g)}** field values (**{g.match.mean():.0%}**), and on "
                    f"**{key.match.mean():.0%}** of the four fields the findings rest on (relevance, came back or not, "
                    "what they used instead, main reason).")
        per = (g.groupby("field", sort=False).match.agg(Compared="size", Agreed="sum").reset_index()
               .rename(columns={"field": "Field"}))
        per["Agreement"] = (per.Agreed / per.Compared * 100).round().astype(int).astype(str) + "%"
        names = {"is_relevant": "Relevant to the question", "category": "Service", "stage": "Stage of the journey",
                 "return_signal": "Came back or not", "need_trigger": "What triggered the need",
                 "alternative": "What they used instead", "main_reason": "Main reason", "household": "Household",
                 "city_tier": "City", "acquisition": "How they found UC"}
        per["Field"] = per.Field.map(names)
        st.dataframe(per, hide_index=True, width="stretch")
        st.caption("Fields other than relevance are compared on the items the labeller judged relevant. Most category "
                   "misses are 'about the app in general' vs 'can't tell'. With 24 items, rates are rough (about ±7 points).")
        with st.expander(f"The {int((~g.match).sum())} disagreements"):
            st.dataframe(g[~g.match].assign(field=lambda d: d.field.map(names), human=lambda d: d.human.map(pretty),
                                            ai=lambda d: d.ai.map(pretty))
                         .rename(columns={"uid": "Item", "source": "Source", "field": "Field", "human": "Hand label",
                                          "ai": "AI"})[["Item", "Source", "Field", "Hand label", "AI"]],
                         hide_index=True, width="stretch")

    st.subheader("Where AI output was rejected or corrected")
    st.markdown("""1. **Test batch before the full run:** "UC should add nail art" was tagged *didn't know UC offers it* →
new code *service not offered*; "another UrbanClap" (an insult in a competitor review) was tagged as *praise* → competitor
rule tightened; the AI guessed *why* someone booked from the service type → *need trigger* only when the text says so.
2. **Privacy filter (our own rule, not the AI):** an over-broad name mask turned "I am very happy" into "I am [NAME]" in
1,184 items → narrowed to real names.
3. **Quotes:** quotes stitched from exact pieces with "…" are accepted; any reworded quote is flagged and never shown.""")
    st.subheader("Limitations")
    st.markdown("""- Public data rarely states **household, city or how someone found UC**: splits use only items that say so.
- **People who quietly stopped using UC** almost never post: the engine shows this gap; interviews fill it.
- consumercomplaints.in lists only its 168 most recent UC complaints; the general home-service YouTube set is small.
- Tags come from one model (`gemini-3.5-flash-lite`), prompt `extract_v1`; the golden set is small (24).""")
    if EVIDENCE_LOG_URL:
        st.markdown(f"[Full AI Evidence Log]({EVIDENCE_LOG_URL})")

st.markdown('<div class="hs-foot">Independent student research project · <b>not affiliated with or endorsed by Urban '
            'Company</b> · public posts only, personal data removed<br>Stack: Python · Gemini API (Groq backup) · Streamlit'
            '</div>', unsafe_allow_html=True)
