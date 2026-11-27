"""Compares the hand labels in data/golden_set.xlsx with the AI's tags for the same 24 items.

Order matters (keeps the test fair):
  1. The labeller fills data/golden_set.xlsx by hand and saves it.
  2. python step5_extract.py golden      -> AI tags the 24 items, same prompt (data/tagged_golden.jsonl)
  2b. python step5_verify.py  then  python step5_verify.py apply   -> same evidence check as everything else
  3. python golden_agreement.py          -> data/golden_agreement.csv (item x field) + data/golden_summary.csv

Rules:
  - is_relevant is compared on all items.
  - Every other field is compared only where the human said is_relevant = yes (the sheet says to leave the
    rest blank for off-topic items).
  - main_reason is also compared at node level (N/C/W/F/+), since the analysis groups reasons by node.
"""
import json
import sys
from pathlib import Path

import pandas as pd

import taxonomy as T

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIELDS = list(T.LABEL_FIELDS)
KEY_FIELDS = ["is_relevant", "return_signal", "alternative", "main_reason"]   # the ones the findings rest on


def _v(x) -> str:
    return "" if pd.isna(x) else str(x).strip().lower()


def load_human(path):
    g = pd.read_excel(path, sheet_name="golden_set", dtype=str)
    problems = []
    for r in g.itertuples():
        rel = _v(r.is_relevant)
        if rel not in ("yes", "no"):
            problems.append(f"{r.uid}: is_relevant is empty")
            continue
        if rel == "yes":
            missing = [f for f in FIELDS if not _v(getattr(r, f))]
            if missing:
                problems.append(f"{r.uid}: empty {', '.join(missing)}")
        for f in FIELDS:
            val = _v(getattr(r, f))
            if val and val not in T.LABEL_FIELDS[f]:
                problems.append(f"{r.uid}: {f} = {val!r} is not an allowed value")
    return g, problems


def load_ai(path):
    recs = [json.loads(l) for l in Path(path).open(encoding="utf-8") if l.strip()]
    return {r["uid"]: r for r in recs}


def compare(g, ai):
    rows = []
    for r in g.itertuples():
        a = ai.get(r.uid)
        if a is None:
            continue
        human_rel = _v(r.is_relevant)
        for f in FIELDS:
            if f != "is_relevant" and human_rel != "yes":
                continue
            h, m = _v(getattr(r, f)), _v(a.get(f))
            rows.append({"uid": r.uid, "source": r.source, "field": f, "human": h, "ai": m, "match": h == m})
        if human_rel == "yes":
            h, m = T.node_for(_v(r.main_reason)), (a.get("node") or T.node_for(_v(a.get("main_reason"))))
            rows.append({"uid": r.uid, "source": r.source, "field": "main_reason_node", "human": h, "ai": m,
                         "match": h == m})
    return pd.DataFrame(rows)


def summarise(d):
    s = d.groupby("field", sort=False).match.agg(n="size", agree="sum").reset_index()
    s["rate"] = (s.agree / s.n).round(3)
    allf = d[d.field != "main_reason_node"]
    key = d[d.field.isin(KEY_FIELDS)]
    extra = pd.DataFrame([
        {"field": "ALL 10 fields", "n": len(allf), "agree": int(allf.match.sum()), "rate": round(allf.match.mean(), 3)},
        {"field": "KEY 4 fields", "n": len(key), "agree": int(key.match.sum()), "rate": round(key.match.mean(), 3)},
    ])
    return pd.concat([s, extra], ignore_index=True)


def run(labels=DATA / "golden_set.xlsx", ai_path=DATA / "tagged_golden.jsonl", out_dir=DATA):
    g, problems = load_human(labels)
    if problems:
        print("Hand labels are not finished, so nothing was compared:\n  " + "\n  ".join(problems))
        return None
    if not Path(ai_path).exists():
        print("No AI tags for the golden items yet. Run:  python step5_extract.py golden")
        return None
    ai = load_ai(ai_path)
    missing = sorted(set(g.uid) - set(ai))
    if missing:
        print(f"The AI has no tags for {len(missing)} golden item(s): {missing}. Re-run: python step5_extract.py golden")
    d = compare(g, ai)
    s = summarise(d)
    d.to_csv(Path(out_dir) / "golden_agreement.csv", index=False, encoding="utf-8")
    s.to_csv(Path(out_dir) / "golden_summary.csv", index=False, encoding="utf-8")
    print(s.to_string(index=False))
    bad = d[~d.match & (d.field != "main_reason_node")]
    print(f"\n{len(bad)} disagreements (for the Evidence Log failures table):")
    for r in bad.itertuples():
        print(f"  {r.uid} [{r.source}] {r.field}: human={r.human!r} ai={r.ai!r}")
    quotes = [ai[u].get("quote_ok") for u in g.uid if u in ai]
    print(f"\nAI evidence quotes found word for word in the text: {sum(map(bool, quotes))}/{len(quotes)}")
    return s


if __name__ == "__main__":
    a = sys.argv[1:]
    run(*a) if a else run()
