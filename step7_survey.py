"""Step 7: the sign-up survey as a mini-survey. Compares people who came back within ~3 months with those who didn't,
by the things public posts rarely say: what they do first, how they found UC, household, rent/own, city, services used.

Input (never committed): survey_answers/survey_responses.xlsx
Output (totals only, no names): data/survey_summary.csv
Run: python step7_survey.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "survey_answers" / "survey_responses.xlsx"
OUT = ROOT / "data" / "survey_summary.csv"

METROS = {"mumbai", "delhi", "new delhi", "gurgaon", "gurugram", "noida", "bengaluru", "bangalore", "hyderabad",
          "chennai", "pune", "kolkata", "ahmedabad"}
CAME_BACK = {"Yes, usually": "came back", "Sometimes": "came back", "No": "didn't", "Only booked once": "didn't"}


def load():
    d = pd.read_excel(SRC, dtype=str).fillna("")
    d.columns = [c.split(" ", 1)[0] for c in d.columns]           # "Q5 Booked again…" -> "Q5"
    d = d[d.Q2.isin(["In the last month", "1–3 months ago", "3–6 months ago"])].copy()   # booked in the last 6 months
    d["group"] = d.Q5.map(CAME_BACK)
    city = d.Q10.str.strip().str.lower()
    d["city_tier"] = city.map(lambda c: "metro" if c in METROS else "abroad" if c in {"dubai", "singapore"} else "other city")
    d["n_services"] = d.Q3.str.split(";").map(lambda s: "2 or more" if len([x for x in s if x.strip()]) > 1 else "1")
    return d


def crosstab(d, col, label):
    t = pd.crosstab(d[col], d.group).reindex(columns=["came back", "didn't"], fill_value=0)
    t["total"] = t.sum(axis=1)
    t["came back %"] = (100 * t["came back"] / t.total).round().astype(int)
    t = t.reset_index().rename(columns={col: "answer"})
    t.insert(0, "question", label)
    return t.sort_values("total", ascending=False)


def main():
    d = load()
    parts = [crosstab(d, "Q6", "What they do first when the home needs something"),
             crosstab(d, "Q7", "How they first heard about UC"),
             crosstab(d, "Q8", "Who they live with"),
             crosstab(d, "Q9", "Rent or own"),
             crosstab(d, "city_tier", "City"),
             crosstab(d, "n_services", "Services booked on UC"),
             crosstab(d, "Q4", "Total completed UC bookings")]
    out = pd.concat(parts, ignore_index=True)
    out.to_csv(OUT, index=False, encoding="utf-8")
    back, left = (d.group == "came back").sum(), (d.group == "didn't").sum()
    print(f"{len(d)} qualifying responses (booked in the last 6 months): "
          f"{back} came back within ~3 months, {left} didn't\n")
    pd.set_option("display.width", 200)
    for q, g in out.groupby("question", sort=False):
        print(f"== {q}")
        print(g.drop(columns="question").to_string(index=False), "\n")


if __name__ == "__main__":
    main()
