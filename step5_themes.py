"""Step 5b: theme discovery, with a human review step in the middle.

  python step5_themes.py propose   -> AI proposes themes from unmet needs / expectations / reasons
                                      saves data/themes_ai_v1.json (never edited) and data/themes.json (YOU edit)
  (you)  edit data/themes.json      -> merge / rename / split / fix themes; log each change in evidence_log.md §5
  python step5_themes.py assign    -> assigns every relevant item that carries a signal to one theme,
                                      then applies RULES (checked corrections; also: python step5_themes.py rules)
                                      saves data/theme_assignments.csv
"""
import json
import random
import sys
from pathlib import Path

import pandas as pd

import taxonomy as T
from llm import ask_json
from step5_extract import golden_uids, load_all_tagged

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SYSTEM = "You are a senior user-research analyst for a home-services marketplace in India. Output JSON only."
NODES = {"N": "a home-service need comes up within 90 days", "C": "UC comes to mind at that moment",
         "W": "UC wins over the alternatives (same pro directly, local person, referral, DIY...)",
         "F": "the booking completes and qualifies (no redo/refund)",
         "+": "a reason customers DO come back (strength, not a gap)"}


def load_tagged(include_golden=False):
    t = pd.DataFrame(load_all_tagged()).drop_duplicates("uid", keep="last")
    if not include_golden:                               # theme proposals never see the golden items
        t = t[~t.uid.isin(golden_uids())]
    # InstaHelp is outside the metric (core-category bookings only), so it is neither themed nor ranked
    return t[(t.is_relevant == "yes") & (t.category != "instahelp_house_help")]


def signal_line(r):
    bits = [r.main_reason]
    if r.alternative not in ("none", "unknown"):
        bits.append(f"alt={r.alternative}")
    if r.return_signal != "unknown":
        bits.append(f"ret={r.return_signal}")
    text = " / ".join(x for x in (r.unmet_need, r.expectation_after_job) if x)
    return f"[{'|'.join(bits)}] {text}"


def propose():
    t = load_tagged()
    t = t[(t.unmet_need.str.len() > 0) | (t.expectation_after_job.str.len() > 0)]
    random.seed(7)
    # stratify so rare-but-important reasons (same pro, local, category unaware...) are not drowned by complaints
    lines = []
    for reason, g in t.groupby("main_reason"):
        g = g.sample(frac=1, random_state=7)
        lines += [signal_line(r) for r in g.head(45).itertuples()]
    random.shuffle(lines)
    nodes = "\n".join(f"  {k}: {v}" for k, v in NODES.items())
    prompt = f"""Below are {len(lines)} signals extracted from Urban Company (UC) app reviews, complaints, YouTube comments
and other public posts (format: [main_reason|alternative|return_signal] unmet need / what they expected after the job).
The business goal: more customers book ANY service again within 90 days of a completed booking.

Group them into 12-16 distinct THEMES that explain why customers do or don't book again.
Rules:
- Specific and actionable for a product team (not "bad service").
- Keep "nothing went wrong but they didn't come back" themes (same pro off the app, local person is faster, didn't know
  UC does X, no reminder of when it's due, too small a job...) SEPARATE from service-failure themes (no-show,
  poor quality, extra charges, refund/support).
- Keep themes about what customers EXPECT AFTER the job (warranty, follow-up, results lasting) as their own themes.
- Include one theme "other" for leftovers.
- For each theme give the metric-tree node:
{nodes}
- controllability (1-3): can a product feature on the CUSTOMER side fix it, WITHOUT discounts, coupons, memberships,
  price changes, or changing what professionals earn or how they are managed? 3 = clearly yes. One-line reason.

Return {{"themes": [{{"id": "short_snake_case", "name": "...", "definition": "one sentence", "node": "N|C|W|F|+",
"went_wrong": true/false, "controllability": 1-3, "controllability_reason": "...", "example_signals": ["...", "..."]}}]}}

SIGNALS:
""" + "\n".join(lines)
    res, provider = ask_json(prompt, system=SYSTEM, quality=True, temperature=0.2)
    out = {"proposed_by": provider, "based_on_signals": len(lines), "themes": res["themes"]}
    (DATA / "themes_ai_v1.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    edit = DATA / "themes.json"
    if not edit.exists():
        edit.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(out['themes'])} themes proposed via {provider} from {len(lines)} signals:")
    for th in out["themes"]:
        print(f"  [{th['node']}] {'FAIL' if th.get('went_wrong') else 'ok  '} {th['id']}: {th['name']} "
              f"(ctrl {th['controllability']})")
    print("\nNow review data/themes.json, log changes in evidence_log.md §5, then run: assign")


def assign(max_chunks=None):
    themes = json.loads((DATA / "themes.json").read_text(encoding="utf-8"))["themes"]
    ids = {th["id"] for th in themes}
    fallback = "other" if "other" in ids else themes[-1]["id"]
    menu = "\n".join(f"- {th['id']}: {th['name']} - {th['definition']}" for th in themes)
    t = load_tagged(include_golden=True)
    # relevant but no signal (e.g. "nice service"): praise goes to its own bucket, not forced into a theme
    signal = (t.unmet_need.str.len() > 0) | (t.expectation_after_job.str.len() > 0) | \
             (~t.main_reason.isin(["none", "other", "trust_quality_convenience"]))
    no_sig = t[~signal]
    t = t[signal]
    out_path = DATA / "theme_assignments.csv"
    done = pd.read_csv(out_path) if out_path.exists() else pd.DataFrame(columns=["uid", "theme"])
    done = done[(done.theme.isin(ids) & done.uid.isin(t.uid)) | done.uid.isin(no_sig.uid)]
    todo = t[~t.uid.isin(done.uid)]
    print(f"{len(no_sig)} relevant items are praise/no signal (theme = praise_or_no_signal); {len(todo)} to assign")
    rows = [r for r in done.to_dict("records") if r["uid"] not in set(no_sig.uid)] + \
           [{"uid": u, "theme": "praise_or_no_signal"} for u in no_sig.uid]
    for i in range(0, len(todo), 60):
        if max_chunks and i // 60 >= max_chunks:
            break
        chunk = todo.iloc[i:i + 60]
        items = [{"uid": r.uid, "main_reason": r.main_reason, "alternative": r.alternative,
                  "return_signal": r.return_signal, "unmet_need": r.unmet_need,
                  "expected_after_job": r.expectation_after_job, "quote": r.evidence_quote[:200]}
                 for r in chunk.itertuples()]
        prompt = (f"Assign each item to exactly ONE theme id.\nTHEMES:\n{menu}\n\n"
                  f'Return {{"items": [{{"uid": ..., "theme": ...}}]}}\n\nITEMS:\n{json.dumps(items, ensure_ascii=False)}')
        try:
            res, provider = ask_json(prompt, system=SYSTEM)
        except Exception as e:
            print(f"  chunk {i // 60 + 1} failed: {str(e)[:150]} (re-run assign to retry)")
            continue
        got = {str(x.get("uid")): x.get("theme") for x in res.get("items", [])}
        for r in chunk.itertuples():
            if r.uid in got:
                rows.append({"uid": r.uid, "theme": got[r.uid] if got[r.uid] in ids else fallback})
        pd.DataFrame(rows).to_csv(out_path, index=False)
        print(f"  chunk {i // 60 + 1}/{-(-len(todo) // 60)}: {len(got)} assigned via {provider}", flush=True)
    print(pd.DataFrame(rows).theme.value_counts().to_string())


# Rules applied after the AI assignment, each found by reading a sample of the assigned items (Evidence Log §5).
RULES = [
    # 27 Nov: 153 of 222 items in "Category & Service Unawareness" were requests for a service UC does NOT offer
    # (cook, laser eyebrows, floor-only cleaning). The theme's definition is not FINDING a service UC does offer,
    # so these go to the service/location gap theme.
    ("category_unawareness_discovery", "service_not_offered", "unsupported_location_or_service_gap"),
]


def apply_rules():
    a = pd.read_csv(DATA / "theme_assignments.csv")
    t = load_tagged(include_golden=True)[["uid", "main_reason"]]
    m = a.merge(t, on="uid", how="left")
    for theme, reason, new in RULES:
        hit = (m.theme == theme) & (m.main_reason == reason)
        print(f"rule: {theme} + main_reason={reason} -> {new}: {int(hit.sum())} items")
        m.loc[hit, "theme"] = new
    m[["uid", "theme"]].to_csv(DATA / "theme_assignments.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1:2] == ["assign"]:
        assign(int(sys.argv[2]) if len(sys.argv) > 2 else None)
        apply_rules()
    elif sys.argv[1:2] == ["rules"]:
        apply_rules()
    else:
        propose()
