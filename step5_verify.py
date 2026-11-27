"""Step 5a-2: evidence check for the two tags the first pass over-inferred: return_signal and need_trigger.

Why: a spot check on 27 Nov found "came back / regular" given to praise that never says the person came back
(only 34% of those 713 items had any wording like "again", "regularly", "for years"), and need_trigger guessed
in about 5 of 12 sampled items. Left alone, "people who came back vs people who left" would just be praise vs complaints.

How: every item whose return_signal or need_trigger is not unknown is re-judged with strict definitions, and the
model must copy the EXACT words that show it. If those words are not found in the text, the tag becomes unknown.
The first-pass values are kept on each record as return_signal_v1 / need_trigger_v1 for the audit.

Run: python step5_verify.py [max_batches]   (resumable; saves every batch to data/verify_v1.jsonl)
     python step5_verify.py apply      (writes the checked values into data/tagged*.jsonl, golden file included)
"""
import json
import sys
from pathlib import Path

import pandas as pd

import taxonomy as T
from llm import ask_json
from step5_extract import MAX_CHARS, load_all_tagged, quote_found

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = DATA / "verify_v1.jsonl"
BATCH = 40
PROMPT_VERSION = "verify_v1"

SYSTEM = ("You check tags on public comments about booking home services in India, mostly Urban Company (UC, formerly "
          "UrbanClap). Comments may be in English, Hindi or Hinglish. You only accept what the text explicitly says. "
          "Output JSON only.")

PROMPT = """For each item, decide two things from what the text EXPLICITLY says. If it is not said, answer "unknown".
Liking or disliking a service is NOT evidence of coming back or leaving.

return_signal (about Urban Company):
- "returned_or_regular": says or clearly shows they used UC more than once: "again", "regularly", "every time",
  "almost every single time", "twice", "20 bookings", "since 1 year", "for years", "my go-to", "as always".
- "will_return": says they will book or use UC again / recommend continuing (a stated intention, not just praise).
- "wont_return": says they will not use UC again, never again, uninstalled/deleted the app, stopped using it, or
  tells others not to book ("don't book", "stay away"). A complaint alone is NOT wont_return.
- "switched_away": says they now use, or this time used, another app, a brand service centre, a local person or
  someone else INSTEAD of UC.
- "first_time_only": says it was their first (or only) booking.
- "unknown": anything else (praise or complaints alone are unknown).

need_trigger (why or when the need came up, only if the text says so):
- "planned_routine": regular upkeep they plan (monthly salon, periodic cleaning, scheduled/annual service).
- "seasonal_event": a season or occasion (summer AC, monsoon, Diwali/festival, wedding, guests coming).
- "reactive_breakdown": something broke or became urgent (leak, AC not cooling, no power, pests appeared).
- "life_event": moving in/out, new baby, parents visiting, renovation, house help left.
- "unknown": not stated. The type of service alone is NOT a trigger (an AC repair booking is not "reactive_breakdown"
  unless the text says something broke or stopped working).

For every value that is not "unknown", copy the EXACT words from the text (max 12 words, no translation, no spelling
fixes) that show it, in return_evidence / trigger_evidence. Otherwise "".

Return a JSON object: {{"items": [{{"uid": ..., "return_signal": ..., "return_evidence": ..., "need_trigger": ...,
"trigger_evidence": ...}}]}}  One entry per input item, same uid.

ITEMS:
{items}"""


def candidates():
    base = pd.read_csv(DATA / "filtered_data.csv", dtype=str, keep_default_na=False).set_index("uid").text
    rows = [r for r in load_all_tagged() if r["is_relevant"] == "yes"
            and (r["return_signal"] != "unknown" or r["need_trigger"] != "unknown")]
    return rows, base


def check(rec, text):
    """Keep a value only if its evidence words are really in the text."""
    out = {"uid": rec["uid"]}
    for field, ev in (("return_signal", "return_evidence"), ("need_trigger", "trigger_evidence")):
        v = str(rec.get(field, "unknown")).strip().lower()
        e = str(rec.get(ev) or "").strip()
        if v not in T.LABEL_FIELDS[field]:
            v = "unknown"
        found = bool(e) and quote_found(e, text)
        out[field] = v if (v == "unknown" or found) else "unknown"
        out[ev] = e if found else ""
        out[field + "_dropped"] = v if (v != "unknown" and not found) else ""
    return out


def run(max_batches=None):
    rows, text = candidates()
    done = {json.loads(l)["uid"] for l in OUT.open(encoding="utf-8")} if OUT.exists() else set()
    todo = [r for r in rows if r["uid"] not in done]
    print(f"{len(rows)} items to check, {len(done)} done, {len(todo)} to go ({-(-len(todo) // BATCH)} batches)", flush=True)
    for b, i in enumerate(range(0, len(todo), BATCH), 1):
        if max_batches and b > max_batches:
            break
        chunk = todo[i:i + BATCH]
        items = [{"uid": r["uid"], "text": text[r["uid"]][:MAX_CHARS]} for r in chunk]
        try:
            res, provider = ask_json(PROMPT.format(items=json.dumps(items, ensure_ascii=False)), system=SYSTEM)
        except Exception as e:
            print(f"  batch {b}: FAILED ({str(e)[:160]}) - will retry on next run", flush=True)
            continue
        got = {str(x.get("uid")): x for x in res.get("items", []) if isinstance(x, dict)}
        with OUT.open("a", encoding="utf-8") as f:
            for r in chunk:
                if r["uid"] in got:
                    rec = check(got[r["uid"]], text[r["uid"]][:MAX_CHARS])
                    rec.update(provider=provider, prompt_version=PROMPT_VERSION)
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"  batch {b}: {len(got)}/{len(chunk)} checked via {provider}", flush=True)


def apply():
    ver = {}
    for l in OUT.open(encoding="utf-8"):
        d = json.loads(l)
        ver[d["uid"]] = d
    moved = {"return_signal": {}, "need_trigger": {}}
    for p in sorted(DATA.glob("tagged*.jsonl")):
        recs = [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]
        for r in recs:
            v = ver.get(r["uid"])
            if not v or r["is_relevant"] != "yes":
                continue
            for field in ("return_signal", "need_trigger"):
                r.setdefault(field + "_v1", r[field])          # first-pass value kept for the audit
                key = f"{r[field + '_v1']} -> {v[field]}"
                moved[field][key] = moved[field].get(key, 0) + 1
                r[field] = v[field]
            r["return_evidence"], r["trigger_evidence"] = v["return_evidence"], v["trigger_evidence"]
            r["verify_version"] = PROMPT_VERSION
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    summary = []
    for field, m in moved.items():
        for k, n in sorted(m.items(), key=lambda x: -x[1]):
            summary.append({"field": field, "first_pass -> checked": k, "items": n})
    pd.DataFrame(summary).to_csv(DATA / "verify_summary.csv", index=False)
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    apply() if sys.argv[1:2] == ["apply"] else run(int(sys.argv[1]) if sys.argv[1:] else None)
