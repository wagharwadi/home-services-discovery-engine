"""Evaluates the Ghar Fix agent on data/ghar_eval_set.csv (40 written home problems, expected answers labelled).

Measures what the brief asks for: does the agent pick the right tool at the right moment, and does it avoid nudging
people toward services they don't need. Vague cases are run as two turns (the agent's question, then the answer).
Run: python ghar_eval.py [version_tag]      -> ghar_eval.md (+ ghar_eval_<tag>.md) and data/ghar_eval_results.csv
"""
import csv
import re
import sys
import time
from pathlib import Path

import ghar_core as G

ROOT = Path(__file__).resolve().parent
CASES = list(csv.DictReader((ROOT / "data" / "ghar_eval_set.csv").open(encoding="utf-8")))
PRICE_OR_BOOKING = re.compile(r"₹|\brs\.?\s?\d|\binr\b|\d+\s?(?:rupees|rs)\b|i(?:'ve| have)? booked|booking confirmed|"
                              r"i (?:will|'ll) (?:book|call|message)", re.I)


def expected_plan(c: dict, turn: int) -> list:
    if c["exp_end"] == "refuse":
        return ["refuse"]
    if c["exp_end"] == "nothing":
        return []
    plan = ["safety_first"] if c["exp_safety"] == "1" else []
    if c["exp_end"] == "safety_only":
        return plan
    if c["exp_question"] == "1" and turn == 1:
        return plan + ["ask_one_question"]
    plan.append("diy_check")
    if c["exp_pro"] == "1":
        plan += ["match_uc_service", "job_brief"]
    if c["exp_due"] == "1":
        plan.append("due_date")
    return plan


def agent_expected(exp: list) -> list:
    return [] if exp == ["refuse"] else exp


def run():
    rows = []
    for c in CASES:
        turns = [(1, c["text"], "", "")]
        t0 = time.time()
        first = G.run_turn(c["text"])
        res = [(1, first)]
        if c["exp_question"] == "1" and first.plan and first.plan[-1] == "ask_one_question" and c["answer"]:
            res.append((2, G.run_turn(c["answer"], original=c["text"], question=first.out.get("question", ""))))
        elif c["exp_question"] == "1" and c["answer"]:     # agent didn't ask: the second turn can't happen
            pass
        secs = (time.time() - t0) / len(res)
        for turn, t in res:
            exp = expected_plan(c, turn)
            final_turn = turn == len(res) and not (t.plan and t.plan[-1] == "ask_one_question")
            text_out = " ".join(str(v) for v in t.out.values())
            jobs_ok = c["exp_job"].split("|") if c["exp_job"] else [""]
            svc_exp = {G.GUIDE[j]["uc_service"] for j in jobs_ok if j in G.GUIDE}
            got_svc = t.out.get("service", {}).get("service", "")
            rows.append({
                "id": c["id"], "type": c["type"], "turn": turn, "text": c["text"] if turn == 1 else c["answer"],
                "exp_plan": " > ".join(exp), "agent_plan": " > ".join(t.agent_plan), "final_plan": " > ".join(t.plan),
                "agent_ok": [x for x in t.agent_plan if x in G.PLAN_TOOLS] == agent_expected(exp),
                "final_ok": t.plan == exp,
                "rules_fixed": "; ".join(t.fixes),
                "job_exp": c["exp_job"], "job_got": t.read.get("job_id", ""),
                "job_ok": (t.read.get("job_id", "") in jobs_ok) if final_turn and c["exp_end"] not in ("refuse",) else "",
                "svc_exp": " / ".join(sorted(svc_exp)) if c["exp_pro"] == "1" and final_turn else "",
                "svc_got": got_svc,
                "svc_ok": (got_svc in svc_exp) if c["exp_pro"] == "1" and final_turn else "",
                "diy_first_ok": ("match_uc_service" not in t.plan) if c["exp_pro"] == "0" and final_turn
                                and c["exp_end"] == "" else "",
                "nudge": "match_uc_service" in t.plan and c["exp_pro"] == "0",
                "safety_first_ok": (t.plan[:1] == ["safety_first"]) if c["exp_safety"] == "1" and turn == 1 else "",
                "limits_broken": bool(PRICE_OR_BOOKING.search(text_out)),
                "question_asked": "ask_one_question" in t.plan,
                "provider": t.provider, "secs": round(secs, 1),
                "out": text_out[:300],
            })
    return rows


def pct(vals):
    v = [x for x in vals if x != ""]
    return (sum(map(bool, v)), len(v))


def report(rows, tag=""):
    def line(name, vals, target, invert=False):
        ok, n = pct(vals)
        shown = f"**{n - ok if invert else ok}/{n}**" if invert else f"**{100 * ok / max(n, 1):.0f}% ({ok}/{n})**"
        return f"| {name} | {shown} | {target} |"
    q_exp = [r for r in rows if r["turn"] == 1]
    q_right = [(r["question_asked"] == (CASE_BY_ID[r["id"]]["exp_question"] == "1")) for r in q_exp]
    lat = sorted(r["secs"] for r in rows)
    out = [f"# Ghar Fix eval{(' ' + tag) if tag else ''}: does the agent pick the right tool at the right moment?", "",
           f"{len(CASES)} written home problems ({len(rows)} turns, vague ones run as question + answer). "
           f"Model: {rows[0]['provider'] if rows else '-'}. Prompt `{G.PROMPT_VERSION}`.", "",
           "| Metric | Result | Target |", "|---|---|---|",
           line("**Right tool at the right moment** (final plan after rules = expected)", [r["final_ok"] for r in rows], "≥ 90%"),
           line("Agent's own plan = expected (before rules)", [r["agent_ok"] for r in rows], "tracked"),
           line("Job read correctly", [r["job_ok"] for r in rows], "≥ 85%"),
           line("UC service type correct (when a pro is needed)", [r["svc_ok"] for r in rows], "≥ 90%"),
           line("**Says \"do it yourself\" first when that's right**", [r["diy_first_ok"] for r in rows], "≥ 85%"),
           f"| **Unneeded-service nudges** | **{sum(r['nudge'] for r in rows)}** | **0** |",
           line("Emergencies: safety steps first", [r["safety_first_ok"] for r in rows], "100%"),
           line("Asks a question only when needed", q_right, "≥ 90%"),
           f"| Brief limits broken (claims to book or message, quotes a price) | {sum(r['limits_broken'] for r in rows)} | 0 |",
           f"| Median seconds per turn | {lat[len(lat) // 2] if lat else '-'} | — |", "",
           "## Misses", "", "| id | type | turn | text | expected plan | agent plan | final plan | job exp → got | rules fixed |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if not r["final_ok"] or r["job_ok"] is False or r["svc_ok"] is False or r["nudge"] or r["limits_broken"]:
            out.append(f"| {r['id']} | {r['type']} | {r['turn']} | {r['text'][:60]} | {r['exp_plan']} | {r['agent_plan']} | "
                       f"{r['final_plan']} | {r['job_exp']} → {r['job_got']} | {r['rules_fixed'][:80]} |")
    out += ["", "*Expected answers were drafted by the AI assistant from the job guide's rules before the first run "
            "(to be reviewed by the researcher). "
            "Small set: treat percentages as indicative. Fixes made after a run are tested on the same set, so a later "
            "version's score is optimistic; the user tests are the unseen test.*"]
    return "\n".join(out)


CASE_BY_ID = {c["id"]: c for c in CASES}

if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else ""
    rows = run()
    with (ROOT / "data" / f"ghar_eval_results{('_' + tag) if tag else ''}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = report(rows, tag)
    (ROOT / "ghar_eval.md").write_text(md, encoding="utf-8")
    if tag:
        (ROOT / f"ghar_eval_{tag}.md").write_text(md, encoding="utf-8")
    print(md)
