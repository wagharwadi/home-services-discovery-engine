"""Step 4: pick ~24 items for hand-labelling, BEFORE any AI tagging.

Picking uses only keyword rules and a fixed random seed (no AI), so the golden set stays independent of the engine.
UC filings are left out (company voice, not a customer's). Output: data/golden_set.xlsx with empty label columns,
dropdowns from taxonomy.py and a how-to tab. Run: python make_golden_set.py
"""
import warnings
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

import taxonomy as T

warnings.filterwarnings("ignore", "This pattern")
ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "data" / "filtered_data.csv", dtype=str, keep_default_na=False)
df = df[(df.source != "uc_filings") & df.text.str.len().between(60, 700)]   # readable length for labelling

# bucket -> (regex, how many, extra filter). Rarer / harder buckets pick first.
BUCKETS = [
    ("same pro, off the app",   r"directly|his number|her number|personal number|outside (the )?app|without (the )?app|contact(ed)? (him|her)\b", 2, None),
    ("local / referral alternative", r"\blocal\b|nearby|society|watchman|neighbou?r|whatsapp|parlou?r", 3, None),
    ("stopped using / switched", r"never (again|use|book)|uninstall|stopped using|switch(ed)? to|will not use|won'?t use|no more using|deleted the app", 3, None),
    ("regular / repeat user",    r"\bregular(ly)?\b|every (month|time)|always (book|use)|been using|loyal|again and again|second time|for (years|\d+ years)", 3, None),
    ("after the job: warranty / redo", r"warranty|after (the )?service|after \d+ days|revisit|re-?do\b|within \d+ days", 2, None),
    ("price vs other options",   r"expensive|costly|overpriced|cheaper", 2, None),
    ("urgent breakdown",         r"urgent|emergency|stopped working|leak|not cooling|broke", 2, None),
    ("HAPPY but...: 4-5 star with a 'but'", r"\bbut\b|however|only (issue|problem)|\bwish\b|except", 2, "happy"),
    ("HARD: Hinglish",           r"\b(hai|kya|nahi|karna|kaise|hoga|krna|mera|bahut|accha|acha|hota)\b", 2, None),
    ("beauty category",          r"facial|wax|salon|threading|haircut|massage", 1, None),
]
BUCKETS.insert(0, ("DISTRACTOR: probably off-topic", r"^(?!.*(urban|\buc\b|book|app|company)).*$", 2, "youtube"))
SOURCE_CAP = {"play_store": 10, "app_store": 4, "consumercomplaints": 3, "youtube_uc": 3, "youtube_general": 2,
              "competitor_apps": 2}

picked, used = [], set()
src_n = {s: 0 for s in SOURCE_CAP}
for name, rx, n, extra in BUCKETS:
    mask = df.text.str.contains(rx, case=False, regex=True)
    if extra == "happy":
        mask &= df.rating.isin(["4", "5"])
    if extra == "youtube":
        mask &= df.source.str.startswith("youtube")
    pool = df[mask & ~df.uid.isin(used)].sample(frac=1, random_state=42)
    got = 0
    for _, r in pool.iterrows():
        if got >= n:
            break
        if src_n.get(r.source, 0) >= SOURCE_CAP.get(r.source, 0):
            continue
        picked.append({**r.to_dict(), "pick_reason": name})
        used.add(r.uid)
        src_n[r.source] += 1
        got += 1
    if got < n:
        print(f"  note: bucket '{name}' filled {got}/{n}")

# top up to 24 from sources still under their cap (complaint site first), same fixed seed
for src in ("consumercomplaints", "play_store", "app_store", "youtube_uc", "competitor_apps"):
    pool = df[(df.source == src) & ~df.uid.isin(used)].sample(frac=1, random_state=42)
    for _, r in pool.iterrows():
        if len(picked) >= 24 or src_n[src] >= SOURCE_CAP[src]:
            break
        picked.append({**r.to_dict(), "pick_reason": "top-up (random, same seed)"})
        used.add(r.uid)
        src_n[src] += 1

gs = pd.DataFrame(picked)
print(f"{len(gs)} items | by source: {gs.source.value_counts().to_dict()}")
print(f"stars (Play/App): {gs[gs.rating != ''].rating.value_counts().sort_index().to_dict()}")
print(gs.pick_reason.value_counts().to_string())

# ---------------------------------------------------------------- Excel
LABELS = {f: list(v) for f, v in T.LABEL_FIELDS.items()}
INFO = ["uid", "source", "rating", "pick_reason", "context", "text"]
cols = INFO + list(LABELS) + ["notes"]

wb = Workbook()
ws = wb.active
ws.title = "golden_set"
lists = wb.create_sheet("lists")
for j, (col, vals) in enumerate(LABELS.items(), 1):
    lists.cell(1, j, col)
    for i, v in enumerate(vals, 2):
        lists.cell(i, j, v)

ws.append(cols)
for _, r in gs.iterrows():
    ws.append([r.get(c, "") for c in INFO] + [""] * (len(cols) - len(INFO)))

head_fill, label_fill = PatternFill("solid", fgColor="DDEBF7"), PatternFill("solid", fgColor="FFF2CC")
for c in ws[1]:
    c.font = Font(bold=True)
    c.fill = head_fill if c.value in INFO else label_fill
widths = {"uid": 10, "source": 13, "rating": 7, "pick_reason": 20, "context": 22, "text": 70, "notes": 30,
          "main_reason": 24, "category": 20, "alternative": 18}
for idx, col in enumerate(cols, 1):
    letter = ws.cell(1, idx).column_letter
    ws.column_dimensions[letter].width = widths.get(col, 16)
    for row in ws.iter_rows(min_row=2, min_col=idx, max_col=idx):
        row[0].alignment = Alignment(wrap_text=True, vertical="top")
    if col in LABELS:
        j = list(LABELS).index(col) + 1
        L = lists.cell(1, j).column_letter
        dv = DataValidation(type="list", formula1=f"=lists!${L}$2:${L}${len(LABELS[col]) + 1}", allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{letter}2:{letter}{len(gs) + 1}")
ws.freeze_panes = "G2"

guide = wb.create_sheet("how_to_label", 0)
lines = [
    "HOW TO LABEL: do this yourself, before seeing any AI output (the brief asks for a golden set 'labelled by hand')",
    "1. Read 'text' ('context' = app, video title, or complaint title/city). Fill every yellow column with the dropdowns.",
    "2. is_relevant = no if it is NOT about a customer's own home-service experience or decision "
    "(e.g. a plumbing technique question, a worker asking for a job). Then leave the rest blank.",
    "3. return_signal, need_trigger, alternative, household, city_tier, acquisition: fill ONLY from what the text says. "
    "If it isn't said, pick 'unknown' (or 'none' for alternative). Don't guess.",
    "4. main_reason = the ONE most important reason the text gives about using / not using UC. "
    "Pure praise = trust_quality_convenience.",
    "5. Use 'notes' for anything odd (e.g. 'two reasons, picked the first', 'not sure').",
    "6. Takes about 30-40 minutes. Do NOT change uid. Save the file and tell me; I compare it with the engine only after.",
    "",
]
for field, allowed in T.LABEL_FIELDS.items():
    lines.append(field.upper())
    lines += [f"   {k}: {T.describe(v)}" for k, v in allowed.items()]
    lines.append("")
for line in lines:
    guide.append([line])
guide["A1"].font = Font(bold=True, size=13)
guide.column_dimensions["A"].width = 130

out = ROOT / "data" / "golden_set.xlsx"
wb.save(out)
print(f"Saved -> {out.relative_to(ROOT)}")
