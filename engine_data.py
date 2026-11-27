"""Builds data/engine_items.csv: the one table the Streamlit app loads (text + AI tags + theme + bias weight).

Run after any change to tagging or themes:  python engine_data.py
Works before themes exist (theme = "not themed yet").
"""
import json
from pathlib import Path

import pandas as pd

from step5_extract import load_all_tagged

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def build():
    base = pd.read_csv(DATA / "filtered_data.csv", dtype=str, keep_default_na=False)
    tagged = pd.DataFrame(load_all_tagged()).drop_duplicates("uid", keep="last").drop(columns=["source"], errors="ignore")
    df = base.merge(tagged, on="uid", how="left")
    df["is_relevant"] = df.is_relevant.fillna("").eq("yes")
    df["tagged"] = df.provider.notna()
    # core = counts toward the metric (InstaHelp excluded); the Findings tab and step5_analyze use core items only
    df["core"] = df.is_relevant & (df.category.fillna("") != "instahelp_house_help")

    # bias weight for Play reviews: real star share / share in our star-balanced relevant sample
    hist = json.loads((DATA / "raw" / "play_store_meta.json").read_text())["histogram"]
    real = {str(i + 1): h / sum(hist) for i, h in enumerate(hist)}
    play = df.core & (df.source == "play_store")
    sample = df[play].rating.value_counts(normalize=True).to_dict()
    df["w"] = 1.0
    df.loc[play, "w"] = df.loc[play, "rating"].map(lambda s: real.get(s, 0) / sample.get(s, 1)).fillna(0)

    tpath, apath = DATA / "themes.json", DATA / "theme_assignments.csv"
    names = {}
    if tpath.exists() and apath.exists():
        names = {t["id"]: t["name"] for t in json.loads(tpath.read_text(encoding="utf-8"))["themes"]}
        df = df.merge(pd.read_csv(apath), on="uid", how="left")
    else:
        df["theme"] = None
    names["praise_or_no_signal"] = "Praise / no specific signal"
    df["theme"] = df.theme.fillna("not_themed")
    df["theme_name"] = df.theme.map(names).fillna("Not themed yet")
    insta = df.is_relevant & ~df.core
    df.loc[insta, "theme"], df.loc[insta, "theme_name"] = "instahelp_out_of_scope", "InstaHelp (outside the metric)"

    for c in ["category", "stage", "return_signal", "need_trigger", "alternative", "main_reason", "household",
              "city_tier", "acquisition", "market", "node", "unmet_need", "expectation_after_job", "evidence_quote"]:
        df[c] = df[c].fillna("")
    df["secondary_reasons"] = df.secondary_reasons.map(lambda v: ";".join(v) if isinstance(v, list) else "")
    df["quote_ok"] = df.quote_ok.fillna(False).astype(bool)
    keep = ["uid", "source", "date", "url", "rating", "context", "text", "tagged", "is_relevant", "category", "stage",
            "return_signal", "need_trigger", "alternative", "main_reason", "secondary_reasons", "household", "city_tier",
            "acquisition", "market", "expectation_after_job", "unmet_need", "evidence_quote", "quote_ok", "confidence",
            "node", "theme", "theme_name", "w", "provider", "core"]
    out = df[keep]
    out.to_csv(DATA / "engine_items.csv", index=False, encoding="utf-8")
    return out


if __name__ == "__main__":
    d = build()
    print(f"{len(d)} rows -> data/engine_items.csv | tagged {int(d.tagged.sum())} | relevant {int(d.is_relevant.sum())} "
          f"| themed {int((~d.theme.isin(['not_themed'])).sum())}")
