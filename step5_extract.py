"""Step 5a: structured extraction. Tags every customer item in data/filtered_data.csv with taxonomy.py.

- Batches of 25; saves after EVERY batch to data/tagged*.jsonl (safe to stop and re-run: it resumes).
- UC filings are not tagged here (company voice, shown separately).
- GOLDEN-SET items are SKIPPED until the hand labels are saved (run with `golden` then), so the AI's answers for
  them don't exist while the labeller works. Same prompt version for them as for everything else.
- Every value is checked against taxonomy.py; bad values become unknown/other and are logged.
- evidence_quote is checked word for word against the original text (catches invented or edited quotes).

Run: python step5_extract.py [max_batches] [shard] [n_shards]     e.g. 3 parallel shards: 0 0 3 / 0 1 3 / 0 2 3
     python step5_extract.py golden                                  tag only the 24 golden items (after labelling)
"""
import json
import sys
from pathlib import Path

import pandas as pd

import taxonomy as T
from llm import ask_json

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LOGS = DATA / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
ISSUES = LOGS / "extract_issues.jsonl"
BATCH = 25
MAX_CHARS = 1200
PROMPT_VERSION = "extract_v1"

SYSTEM = ("You are a careful user-research analyst. You tag public comments about booking home services in India "
          "(salon at home, cleaning, AC/appliance repair, plumber/electrician, pest control...), mostly about the "
          "Urban Company (UC, formerly UrbanClap) app. Comments may be in English, Hindi or Hinglish. "
          "You never invent facts that are not in the text. Output JSON only.")

INSTRUCTIONS = """Tag each item below. Use ONLY these allowed values:

{taxonomy}

How to apply them:
- is_relevant = "yes" if the item is about a customer's (or their household's) own experience or decision with a
  home service: choosing/booking a provider, the visit, what happened after the job, or whom they use next time,
  on UC or not. "no" for: people who WORK for UC/other apps talking about their job or earnings, investors/stock/IPO
  talk, how-to repair techniques, spam, unrelated chat. If "no", set every other tag to unknown/none and text fields "".
- return_signal and main_reason are about URBAN COMPANY.
  * Reviews of OTHER apps (source competitor_apps): tag only what they say about UC. "Went back to / UC is better"
    = returned_or_regular + trust_quality_convenience. "UC is costly so I use this app" = switched_away +
    price_vs_alternative. If UC is only named in passing or as an insult ("another UrbanClap"), main_reason = other,
    return_signal = unknown. Never tag the other app's own problems as UC reasons.
  * Comments not about UC at all: return_signal = unknown; main_reason = why they chose or prefer the provider they
    mention (one known trusted person = off_platform_same_pro or pro_inconsistency; cheaper = price_vs_alternative).
- category_unaware is ONLY for not knowing/thinking of UC for a service UC does offer. Asking UC to add a service,
  option or feature it doesn't have = service_not_offered.
- need_trigger ONLY if the text says why or when the need came up (e.g. "AC stopped cooling", "before Diwali",
  "every month", "shifted to a new flat"). Don't infer it from the type of service.
- secondary_reasons: up to 2 OTHER main_reason codes that the text also clearly gives (list, can be empty).
- market: "international" if it mentions AED/Dhs, Dubai, Abu Dhabi, Singapore, SGD, Saudi; "india" if it mentions an
  Indian city, ₹/Rs/rupees or is in Hindi/Hinglish; otherwise "unknown".
- expectation_after_job: what they expected AFTER the job was done (e.g. "results to last a month", "a call to
  check", "warranty fix without chasing", "a reminder for next service"), max 15 words, or "".
- unmet_need: what the person needed and did not get, in plain English, max 15 words, or "".
- evidence_quote: copy an EXACT span (max 25 words) from the text that supports main_reason. Do not translate,
  do not fix spelling.
- confidence: 0.0 to 1.0, how sure you are about main_reason and return_signal.

Return a JSON object: {{"items": [ {{"uid": ..., "is_relevant": ..., "category": ..., "stage": ...,
"return_signal": ..., "need_trigger": ..., "alternative": ..., "main_reason": ..., "secondary_reasons": [...],
"household": ..., "city_tier": ..., "acquisition": ..., "market": ..., "expectation_after_job": ...,
"unmet_need": ..., "evidence_quote": ..., "confidence": ...}} ]}}
One entry per input item, same uid, same order.

ITEMS:
{items}"""

MARKETS = {"india", "international", "unknown"}
DEFAULTS = {"is_relevant": "no", "category": "unknown", "stage": "unknown", "return_signal": "unknown",
            "need_trigger": "unknown", "alternative": "none", "main_reason": "other", "household": "unknown",
            "city_tier": "unknown", "acquisition": "unknown"}
# Near-miss values the model produces -> the allowed value they mean (filled in from extract_issues.jsonl)
SYNONYMS = {
    "is_relevant": {"true": "yes", "false": "no"},
    "alternative": {"brand_service_centre": "other_app", "brand_service_center": "other_app",
                    "off_platform_same_pro": "same_pro_direct", "same_pro": "same_pro_direct",
                    "local": "local_provider", "referral": "referral_network", "house_help": "house_help_landlord",
                    "landlord": "house_help_landlord", "postponed": "postponed_avoided", "competitor_app": "other_app"},
    "acquisition": {"ferred_wom": "referral_wom", "referral": "referral_wom", "word_of_mouth": "referral_wom",
                    "ad": "ad_offer", "offer": "ad_offer"},
    "main_reason": {"same_pro_direct": "off_platform_same_pro", "local_provider": "local_faster_urgent"},
    "return_signal": {"returned": "returned_or_regular", "regular": "returned_or_regular",
                      "switched": "switched_away", "first_time": "first_time_only"},
    "city_tier": {"delhi": "metro", "delhi_ncr": "metro", "mumbai": "metro", "bangalore": "metro", "bengaluru": "metro"},
    "household": {"married": "couple"},
    "need_trigger": {"holiday": "seasonal_event", "festival": "seasonal_event"},
}


def repair():
    """Re-apply SYNONYMS to saved records, using the original model values kept in the issues log."""
    import ast
    orig = {}
    for l in ISSUES.open(encoding="utf-8"):
        d = json.loads(l)
        for fx in d.get("fixes", []):
            if "=" in fx and "->" in fx and not fx.startswith("secondary"):
                field, rest = fx.split("=", 1)
                orig.setdefault(d["uid"], {})[field] = ast.literal_eval(rest.rsplit("->", 1)[0])
    changed = 0
    for p in sorted(DATA.glob("tagged*.jsonl")):
        recs = [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]
        for r in recs:
            for field, old in orig.get(r["uid"], {}).items():
                new = norm(field, old)
                if r["is_relevant"] == "yes" and new in T.LABEL_FIELDS.get(field, {}) and r.get(field) != new:
                    r[field] = new
                    changed += 1
            if r["is_relevant"] == "yes":
                r["node"] = T.node_for(r["main_reason"])
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    print(f"repaired {changed} values from the issues log")


def norm(key, v):
    v = str(v).strip().lower().replace(" ", "_")
    return SYNONYMS.get(key, {}).get(v, v)


def load_all_tagged():
    rows = []
    for p in sorted(DATA.glob("tagged*.jsonl")):
        rows += [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]
    return rows


def _squash(s: str) -> str:
    s = s.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(s.split())


def quote_found(quote: str, text: str) -> bool:
    """True if the quote is copied word for word from the text. A quote stitched from several exact pieces with
    '...' counts (normal excerpting), as long as every piece of 3+ words is found. Any reworded piece = False."""
    q = _squash(quote.strip().strip('"'))
    if not q:
        return True
    t = _squash(text)
    parts = [p.strip(" .,") for p in q.replace("…", "...").split("...")]
    parts = [p for p in parts if len(p.split()) >= 3] or [q]
    return all(p in t for p in parts)


def recheck_quotes():
    """Re-run the quote check over every saved record with the current quote_found()."""
    src = pd.read_csv(DATA / "filtered_data.csv", dtype=str, keep_default_na=False).set_index("uid").text
    before = after = n = 0
    for p in sorted(DATA.glob("tagged*.jsonl")):
        recs = [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]
        for r in recs:
            n += 1
            before += r["quote_ok"]
            r["quote_ok"] = quote_found(r["evidence_quote"], src.get(r["uid"], "")[:MAX_CHARS])
            after += r["quote_ok"]
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    print(f"quotes exact: {before}/{n} before -> {after}/{n} after re-check")


def clean(rec: dict, src: dict):
    """Force every field into the allowed values. Returns (record, list of fixes)."""
    fixes, out = [], {"uid": src["uid"], "source": src["source"]}
    for field, allowed in T.LABEL_FIELDS.items():
        v = norm(field, rec.get(field, DEFAULTS[field]))
        if v not in allowed:
            fixes.append(f"{field}={v!r}->{DEFAULTS[field]}")
            v = DEFAULTS[field]
        out[field] = v
    sec = rec.get("secondary_reasons") or []
    sec = [norm("main_reason", s) for s in (sec if isinstance(sec, list) else [sec])]
    bad = [s for s in sec if s not in T.REASONS]
    if bad:
        fixes.append(f"secondary_reasons dropped {bad}")
    out["secondary_reasons"] = [s for s in sec if s in T.REASONS and s != out["main_reason"]][:2]
    m = norm("market", rec.get("market", "unknown"))
    out["market"] = m if m in MARKETS else "unknown"
    for f, n in (("expectation_after_job", 120), ("unmet_need", 150), ("evidence_quote", 300)):
        out[f] = str(rec.get(f) or "")[:n]
    try:
        out["confidence"] = max(0.0, min(1.0, float(rec.get("confidence", 0.5))))
    except (TypeError, ValueError):
        out["confidence"] = 0.5
    if out["is_relevant"] == "no":
        for f in T.LABEL_FIELDS:
            if f != "is_relevant":
                out[f] = DEFAULTS[f]
        out["secondary_reasons"], out["main_reason"] = [], "none"
    out["quote_ok"] = quote_found(out["evidence_quote"], src["text"])
    out["node"] = T.node_for(out["main_reason"]) if out["is_relevant"] == "yes" else "X"
    return out, fixes


def golden_uids():
    p = DATA / "golden_set.xlsx"
    return set(pd.read_excel(p, sheet_name="golden_set").uid) if p.exists() else set()


def main(max_batches=None, shard=0, n_shards=1, golden_only=False):
    df = pd.read_csv(DATA / "filtered_data.csv", dtype=str, keep_default_na=False)
    df = df[df.source != "uc_filings"]
    gs = golden_uids()
    df = df[df.uid.isin(gs)] if golden_only else df[~df.uid.isin(gs)]

    done = {r["uid"] for r in load_all_tagged()}
    todo = df[~df.uid.isin(done)].iloc[shard::n_shards]
    out = DATA / ("tagged_golden.jsonl" if golden_only else "tagged.jsonl" if n_shards == 1 else f"tagged_{shard}.jsonl")
    print(f"{len(done)} already tagged, {len(todo)} to go ({-(-len(todo) // BATCH)} batches) -> {out.name}", flush=True)

    tax = T.prompt_block()
    for b, start in enumerate(range(0, len(todo), BATCH), 1):
        if max_batches and b > max_batches:
            break
        chunk = todo.iloc[start:start + BATCH]
        items = [{"uid": r.uid, "source": r.source, "rating": r.rating, "title_or_context": r.context[:150],
                  "text": r.text[:MAX_CHARS]} for r in chunk.itertuples()]
        prompt = INSTRUCTIONS.format(taxonomy=tax, items=json.dumps(items, ensure_ascii=False))
        try:
            res, provider = ask_json(prompt, system=SYSTEM)
        except Exception as e:
            print(f"  [{shard}] batch {b}: FAILED ({str(e)[:200]}) - will retry on next run", flush=True)
            continue
        got = {str(x.get("uid")): x for x in res.get("items", []) if isinstance(x, dict)}
        with out.open("a", encoding="utf-8") as f, ISSUES.open("a", encoding="utf-8") as fi:
            for src in items:
                if src["uid"] not in got:
                    fi.write(json.dumps({"uid": src["uid"], "issue": "missing from model output"}) + "\n")
                    continue
                rec, fixes = clean(got[src["uid"]], src)
                rec.update(provider=provider, prompt_version=PROMPT_VERSION)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                if fixes or not rec["quote_ok"]:
                    fi.write(json.dumps({"uid": src["uid"], "fixes": fixes, "quote_ok": rec["quote_ok"]}) + "\n")
        print(f"  [{shard}] batch {b}: {len(got)}/{len(items)} tagged via {provider}", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["golden"]:
        main(golden_only=True)
        sys.exit()
    if sys.argv[1:2] == ["finish"]:          # after ALL workers are done: fix near-miss values, re-check quotes
        repair()
        recheck_quotes()
        sys.exit()
    a = sys.argv[1:] + [None] * 3
    main(int(a[0]) if a[0] and a[0] != "0" else None, int(a[1] or 0), int(a[2] or 1))
