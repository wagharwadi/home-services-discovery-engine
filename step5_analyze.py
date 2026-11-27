"""Step 5c: quantify, correct for bias, compare returners vs non-returners, score opportunities.

Bias correction (the brief's first bias: public posts over-represent bad experiences)
  Play Store reviews were sampled evenly by star (3,000 per star). Each Play item gets weight
  w = real share of its star in ALL UC ratings / share of that star in our relevant sample,
  so "reweighted" numbers describe the typical reviewer, not the complainer. Other sources have no known
  population mix: they are reported side by side, never blended into the reweighted number.

Opportunity score = Reach x Leverage x Controllability x Confidence      (each part shown, not just the total)
  Reach           theme's share of signal-carrying items, Play reweighted; scaled so the biggest theme = 1.0
  Leverage        how directly the theme blocks a 90-day return (metric-tree node):
                  C (UC doesn't come to mind) = 3, W (loses to an alternative) = 3, F (booking fails) = 2,
                  N (no need / someone else decides) = 1; strengths (+) are reported, not ranked
  Controllability 1-3 from data/themes.json: fixable from the customer side within the brief's bans (reviewed by hand)
  Confidence      share of the 6 customer sources where the theme is >= 3% of that source's signal items (0.25-1.0)

Scope: InstaHelp items are left out (the metric counts core-category bookings only).
Segments: category, city, household and acquisition are compared only where >= MIN_N items state them;
  data/segment_coverage.csv says how often each is stated at all.

Outputs: data/opportunities.csv, data/segment_opportunities.csv, data/segment_coverage.csv, data/breakdowns.xlsx,
         step5_results.md
Run: python step5_analyze.py
"""
import json
from pathlib import Path

import pandas as pd

import taxonomy as T
from step5_extract import load_all_tagged

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LEVERAGE = {"C": 3, "W": 3, "F": 2, "N": 1, "X": 0.5}
FAIL_REASONS = {k for k, v in T.REASONS.items() if v[1] == "F"}
QUIET_REASONS = {k for k, v in T.REASONS.items() if v[1] in ("C", "W", "N")}      # "nothing went wrong" reasons
LEFT = {"wont_return", "switched_away"}
CUSTOMER_SOURCES = ["play_store", "app_store", "consumercomplaints", "youtube_uc", "youtube_general", "competitor_apps"]
INSTAHELP = "instahelp_house_help"
SEGMENTS = ["category", "city_tier", "household", "acquisition"]          # the four splits the brief asks for
MIN_N = 30      # a segment needs this many signal items before its theme mix is compared (fewer = shown as "too few")


def segment_compare(sig, group_col, seg_col, min_n=MIN_N):
    """For each value of seg_col: share of each group (theme, or main_reason before themes exist) inside that segment
    vs across all signal items. vs_overall = 100 means the same as overall; 200 = twice as common in this segment.
    complaint_share = % of the segment's Play/App Store items rated 1-2 stars, so a complaint-heavy segment is
    visible rather than mistaken for a real difference."""
    sub = sig[~sig[seg_col].isin(["unknown", "", "none"])]
    if seg_col == "city_tier":
        sub = sub[(sub.market != "international") & (sub[seg_col] != "international")]
    overall = sig[group_col].value_counts(normalize=True)
    rows = []
    for seg, g in sub.groupby(seg_col):
        rated = g[g.rating.isin(["1", "2", "3", "4", "5"])]
        low = round(100 * rated.rating.isin(["1", "2"]).mean(), 0) if len(rated) else None
        for grp, s in g[group_col].value_counts(normalize=True).items():
            rows.append({"segment_field": seg_col, "segment": seg, "n": len(g), "enough": len(g) >= min_n,
                         "group": grp, "group_items": int((g[group_col] == grp).sum()), "share_%": round(100 * s, 1),
                         "overall_%": round(100 * overall.get(grp, 0), 1),
                         "vs_overall": round(100 * s / overall[grp]) if overall.get(grp) else None,
                         "complaint_share_%": low})
    return pd.DataFrame(rows)


def coverage(rel):
    """How often public posts state each segment field at all (the honest limit of public data)."""
    rows = []
    for col in SEGMENTS + ["need_trigger", "alternative", "return_signal"]:
        known = ~rel[col].isin(["unknown", "", "none"])
        row = {"field": col, "known_items": int(known.sum()), "known_%": round(100 * known.mean(), 1)}
        row.update({f"{s}_%": round(100 * known[rel.source == s].mean(), 1) if (rel.source == s).any() else None
                    for s in CUSTOMER_SOURCES})
        rows.append(row)
    return pd.DataFrame(rows)


def load():
    tagged = pd.DataFrame(load_all_tagged()).drop_duplicates("uid", keep="last").drop(columns=["source"], errors="ignore")
    base = pd.read_csv(DATA / "filtered_data.csv", dtype=str, keep_default_na=False)[
        ["uid", "source", "rating", "date", "url", "context", "text"]]
    df = base.merge(tagged, on="uid")
    # Scope: the metric's anchor is a CORE-category booking and InstaHelp is excluded, so InstaHelp items are kept
    # out of every number below (they stay in the dataset and in "Ask the data").
    rel = df[(df.is_relevant == "yes") & (df.category != INSTAHELP)].copy()
    # ---- Play weights
    hist = json.loads((DATA / "raw" / "play_store_meta.json").read_text())["histogram"]
    real = {str(i + 1): h / sum(hist) for i, h in enumerate(hist)}
    play = rel.source == "play_store"
    sample = rel[play].rating.value_counts(normalize=True).to_dict()
    rel["w"] = 1.0
    rel.loc[play, "w"] = rel.loc[play, "rating"].map(lambda s: real.get(s, 0) / sample.get(s, 1))
    # ---- themes
    tpath, apath = DATA / "themes.json", DATA / "theme_assignments.csv"
    themes = {t["id"]: t for t in json.loads(tpath.read_text(encoding="utf-8"))["themes"]} if tpath.exists() else {}
    if apath.exists():
        rel = rel.merge(pd.read_csv(apath), on="uid", how="left")
    rel["theme"] = rel.get("theme", pd.Series(index=rel.index, dtype=str)).fillna("unassigned")
    return df, rel, themes, real


def share(g, col, weighted=False):
    if weighted:
        s = g.groupby(col).w.sum()
        return (100 * s / s.sum()).round(1)
    return (100 * g[col].value_counts(normalize=True)).round(1)


def table(md, title, frame, note=""):
    md += [f"\n## {title}\n"] + ([f"{note}\n"] if note else []) + [frame.to_markdown()]


def main():
    df, rel, themes, real = load()
    play = rel[rel.source == "play_store"]
    md = ["# Step 5 results: Discovery Engine\n",
          f"**Tagged:** {len(df):,} customer items · **relevant:** {len(rel):,} ({100 * len(rel) / len(df):.0f}%) · "
          f"**providers:** {df.provider.value_counts().to_dict()}",
          f"\n**Quote check:** {100 * rel.quote_ok.mean():.1f}% of evidence quotes are copied word for word "
          "(others are never shown as quotes).",
          f"\n**India vs abroad:** {share(rel, 'market').to_dict()} (international items are kept out of the city split).",
          f"\n**Scope:** {int(((df.is_relevant == 'yes') & (df.category == INSTAHELP)).sum()):,} InstaHelp items are kept out "
          "of every number below, because the metric counts core-category bookings only."]

    # 1. reasons: raw vs reweighted vs other sources
    r = pd.DataFrame({
        "Play raw %": share(play, "main_reason"),
        "Play reweighted %": share(play, "main_reason", weighted=True),
        **{f"{s} %": share(rel[rel.source == s], "main_reason") for s in CUSTOMER_SOURCES[1:]},
    }).fillna(0).sort_values("Play reweighted %", ascending=False)
    r.insert(0, "tree", [T.node_for(x) for x in r.index])
    table(md, "1. Main reason given, raw vs bias-corrected", r,
          "Play raw = our star-balanced sample. Play reweighted = what the typical reviewer says "
          f"(real star mix: {', '.join(f'{k}★ {v:.0%}' for k, v in real.items())}).")

    # 2. the 'nothing went wrong' lens
    happy = rel[rel.rating.isin(["4", "5"])]
    left = rel[rel.return_signal.isin(LEFT)]
    quiet_left = left[left.main_reason.isin(QUIET_REASONS)]
    md += ["\n## 2. 'Even when nothing went wrong'\n",
           f"- Items saying they **won't come back or switched away:** {len(left)}. "
           f"Of these, **{len(quiet_left)} ({100 * len(quiet_left) / max(1, len(left)):.0f}%)** give a reason that is NOT "
           "a service failure (UC didn't come to mind, lost to an alternative, someone else decides).",
           f"- 4-5★ items (happy customers) that still name a gap: "
           f"{int((~happy.main_reason.isin(['trust_quality_convenience', 'none', 'other'])).sum())} of {len(happy)}."]
    exp = rel[rel.expectation_after_job.str.len() > 0]
    md.append(f"- Items stating what they **expected after the job:** {len(exp)} "
              f"({100 * len(exp) / len(rel):.1f}% of relevant). By category: "
              f"{exp.category.value_counts().head(6).to_dict()}")
    table(md, "2a. Reasons among 4-5★ reviews (happy customers)", share(happy, "main_reason").head(12).to_frame("%"))

    # 3. returners vs non-returners
    ret = rel[rel.return_signal == "returned_or_regular"]
    cmp_ = pd.DataFrame({"came back / regular %": share(ret, "main_reason"),
                         "won't return / switched %": share(left, "main_reason")}).fillna(0)
    cmp_["gap (left - back)"] = (cmp_.iloc[:, 1] - cmp_.iloc[:, 0]).round(1)
    table(md, "3. What separates people who come back from people who don't", cmp_.sort_values("gap (left - back)",
          ascending=False), f"n = {len(ret)} came back / regular, {len(left)} won't return or switched.")
    alt = pd.DataFrame({"all relevant %": share(rel[rel.alternative != "none"], "alternative"),
                        "won't return / switched %": share(left[left.alternative != "none"], "alternative")}).fillna(0)
    table(md, "3a. What they use instead (when an alternative is named)", alt)

    # 4. splits the brief asks for: first how often public posts even state the segment, then the comparison
    cov = coverage(rel)
    cov.to_csv(DATA / "segment_coverage.csv", index=False)
    table(md, "4. How often public posts state each segment", cov.set_index("field"),
          "City, household and how they found UC are rarely written in a review, so those splits rest on few items. "
          "The interview screener asks all three directly to fill this gap.")
    has_themes = themes and (rel.theme != "unassigned").any()
    group_col = "theme" if has_themes else "main_reason"
    sig = rel[~rel.theme.isin(["praise_or_no_signal", "unassigned"])] if has_themes else \
        rel[~rel.main_reason.isin(["none", "other", "trust_quality_convenience"])]
    seg = pd.concat([segment_compare(sig, group_col, c) for c in SEGMENTS], ignore_index=True)
    seg.to_csv(DATA / "segment_opportunities.csv", index=False)
    for c in SEGMENTS:
        s = seg[seg.segment_field == c]
        if s.empty:
            md.append(f"\n## 4{'abcd'[SEGMENTS.index(c)]}. By {c}: not stated in any item\n")
            continue
        ns = s.drop_duplicates("segment").set_index("segment")
        ok = ns[ns.enough].index
        top = (s[s.segment.isin(ok) & (s.group_items >= 5)].sort_values("vs_overall", ascending=False).groupby("segment").head(3)
               [["segment", "n", "group", "group_items", "share_%", "overall_%", "vs_overall", "complaint_share_%"]])
        thin = ", ".join(f"{k} (n={v})" for k, v in ns[~ns.enough].n.items())
        table(md, f"4{'abcd'[SEGMENTS.index(c)]}. By {c}: what is over-represented in each segment",
              top.set_index("segment") if len(top) else pd.DataFrame({"note": ["no segment has enough items"]}),
              f"Grouped by {group_col}. vs_overall 200 = twice as common as overall. Segments under {MIN_N} items are not "
              f"compared{': ' + thin if thin else ''}.")

    # 5. opportunities (needs themes)
    if themes and (rel.theme != "unassigned").any():
        sig = rel[~rel.theme.isin(["praise_or_no_signal", "unassigned"])]
        src_share = pd.crosstab(sig.theme, sig.source, normalize="columns")
        wshare = sig[sig.source == "play_store"].groupby("theme").w.sum()
        wshare = wshare / wshare.sum()
        rows = []
        for tid, g in sig.groupby("theme"):
            th = themes.get(tid, {"name": tid, "node": "X", "controllability": 1})
            conf = max(0.25, (src_share.loc[tid].reindex(CUSTOMER_SOURCES).fillna(0) >= 0.03).sum() / len(CUSTOMER_SOURCES))
            q = g[g.quote_ok & (g.evidence_quote.str.len() > 20)].sort_values("confidence", ascending=False)
            rows.append({"theme": tid, "name": th["name"], "node": th["node"], "went_wrong": th.get("went_wrong"),
                         "items": len(g), "share_all_%": round(100 * len(g) / len(sig), 1),
                         "share_play_reweighted_%": round(100 * wshare.get(tid, 0), 1),
                         "leverage": LEVERAGE.get(th["node"], 0), "controllability": float(th.get("controllability", 1)),
                         "confidence": round(conf, 2), "top_category": g.category.mode().iloc[0],
                         "quotes": " | ".join(q.evidence_quote.head(2))})
        opp = pd.DataFrame(rows)
        other = sig[sig.source != "play_store"].theme.value_counts(normalize=True)
        opp["share_other_sources_%"] = opp.theme.map(lambda t: round(100 * other.get(t, 0), 1))
        blend = 0.5 * opp["share_play_reweighted_%"] + 0.5 * opp["share_other_sources_%"]
        opp["reach"] = (blend / blend.max()).round(2)
        ranked = opp[~opp.node.isin(["+", "X"])].copy()
        ranked["score"] = (ranked.reach * ranked.leverage * ranked.controllability * ranked.confidence).round(2)
        ranked = ranked.sort_values("score", ascending=False).reset_index(drop=True)
        ranked.index += 1
        # The brief bans "bad experience" as the problem framing and caps what we may build, so an opportunity is
        # eligible only if nothing went wrong (not a service failure) AND it's fixable from the customer side (>= 2).
        ranked["brief_ok"] = ~ranked.went_wrong.fillna(False).astype(bool) & (ranked.controllability >= 2)
        ranked.to_csv(DATA / "opportunities.csv", index_label="rank")
        cols = ["name", "node", "went_wrong", "items", "share_play_reweighted_%", "share_other_sources_%", "reach",
                "leverage", "controllability", "confidence", "score"]
        table(md, "5. Ranked opportunities", ranked[cols],
              "Reach = half bias-corrected Play share + half share in the other 5 customer sources. "
              "Strengths (+) and leftovers (X) are left out of the ranking.")
        md += ["\n### Quotes for the top 3\n"] + [f"**{i}. {r['name']}**: {r.quotes or '-'}\n"
                                                  for i, r in ranked.head(3).iterrows()]
        ok = ranked[ranked.brief_ok]
        table(md, "5b. Opportunities the brief allows (nothing went wrong, fixable from the customer side)",
              ok[cols] if len(ok) else pd.DataFrame({"note": ["none"]}),
              f"{len(ranked) - len(ok)} of {len(ranked)} ranked themes are service failures or need banned fixes "
              "(pricing, pro management). They stay visible above as context, but the brief rules them out as the "
              "problem. The eligible themes are small in public data, which is the brief's second bias (people who "
              "quietly don't come back leave no trace), so the interviews test them.")
        strengths = opp[opp.node == "+"][["name", "items", "share_play_reweighted_%", "share_other_sources_%"]]
        if len(strengths):
            table(md, "5a. Why people come back (strengths, not ranked)", strengths.set_index("name"))
        with pd.ExcelWriter(DATA / "breakdowns.xlsx") as xw:
            ranked.to_excel(xw, sheet_name="opportunities", index_label="rank")
            seg.to_excel(xw, sheet_name="by_segment", index=False)
            cov.to_excel(xw, sheet_name="segment_coverage", index=False)
            for col in ["source", "category", "need_trigger", "city_tier", "household", "acquisition", "alternative",
                        "return_signal", "stage"]:
                pd.crosstab(sig.theme, sig[col], normalize="columns").mul(100).round(1).to_excel(xw, sheet_name=f"by_{col}"[:31])
    else:
        md.append("\n*(Themes not built yet: run step5_themes.py propose, review, then assign.)*")

    (ROOT / "step5_results.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
