"""Builds data/replay.json: every home job the 6 interviewees had after their UC booking (from the interview notes,
step7_synthesis.md), run through the same Ghar Fix agent. Shows what the agent would have said, next to what each
person actually did. No names: people are P1-P6. Answers are cached in data/replay_cache.json, so a run that hits the
AI quota can simply be re-run.
Run: python make_replay.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

import ghar_core as G

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data" / "replay_cache.json"
PARTIAL = "--partial" in sys.argv          # write only what's cached (to test the page layout); never ship this
OUT = ROOT / "data" / ("replay_partial.json" if PARTIAL else "replay.json")

# code, profile, rents?, jobs [(how they'd describe it, what they actually did, kind)], put off [descriptions]
PEOPLE = [
    ("P1", "Surat · family with kids · owns · booked an AC service · didn't book again", False, [
        ("Kitchen tap is dripping", "Society plumber, came in 10 minutes", "local"),
        ("Geyser is not heating, it's under warranty", "Brand's service centre, then a neighbour's electrician", "brand"),
        ("Cockroaches in the kitchen", "A number from a pest-control flyer in the lobby (didn't know UC does pest control)", "local"),
    ], ["Sofa needs cleaning"]),
    ("P2", "Pune · couple · rents · books salon monthly · came back", True, [
        ("Bathroom needs a deep clean before a flat inspection", "Booked UC again the same evening", "uc"),
        ("Washing machine is making a loud noise, it's under warranty", "Called the brand's service number", "brand"),
        ("Bathroom pipe is leaking", "The landlord's plumber", "landlord"),
        ("Need threading and a haircut", "A parlour near the office, at lunch", "local"),
    ], ["Sofa and curtains need cleaning", "AC needs a service"]),
    ("P3", "Bengaluru · flatmates · rents · booked an AC service · didn't book again this time", True, [
        ("Need a haircut", "A walk-in barber near the metro", "local"),
        ("Washing machine is not draining", "The brand's service centre", "brand"),
        ("Tap is leaking under the kitchen sink", "Flatmate taped it, then the building handyman on WhatsApp", "local"),
        ("Fan regulator not working and the MCB keeps tripping", "An electrician met through a UC visit, called directly", "offapp"),
    ], ["Geyser is not heating properly"]),
    ("P4", "Gurgaon · couple · rents · booked a plumber once · never came back", True, [
        ("Bathroom door lock is jammed", "The landlord's carpenter", "landlord"),
        ("Switchboard is sparking", "An electrician's number from the society guard", "local"),
        ("AC filter is dirty", "Cleaned it himself after a YouTube video", "self"),
    ], ["Damp patch on the living room wall"]),
    ("P5", "Chennai · family with kids · owns · books a yearly deep clean · came back", False, [
        ("Cockroaches in the kitchen", "Booked UC pest control", "uc"),
        ("Geyser is not heating", "The apartment association's plumber", "landlord"),
        ("Tube light is not working", "Husband fixed it", "self"),
    ], ["Seepage on the balcony wall"]),
    ("P6", "Bhopal · couple · owns · booked a kitchen deep clean · didn't book again", False, [
        ("Living room wall needs a paint touch-up", "A neighbour's painter, named by 3 people in the society group", "local"),
        ("AC needs servicing", "The local AC shop's technician", "local"),
        ("Bathroom flush is leaking", "A plumber recommended in the society WhatsApp group", "local"),
    ], ["Terrace needs waterproofing"]),
]


def outcome(t: G.Turn, rents: bool, text: str) -> dict:
    o, plan = t.out, t.plan
    job = (o.get("diy") or {}).get("job") or t.read.get("summary", "")
    service = (o.get("service") or {}).get("service", "")
    notes = (o.get("service") or {}).get("notes", [])
    first = (o.get("safety") or (o.get("diy") or {}).get("steps") or [""])[0]
    if "safety_first" in plan:
        kind = "safety"
    elif "match_uc_service" in plan:
        defer = (rents and any("landlord" in n for n in notes)) or ("warranty" in text.lower() and any("warranty" in n for n in notes))
        kind = "brand" if defer else "uc"
    elif "ask_one_question" in plan:
        kind, first = "other", o.get("question", "")
    else:
        kind = "diy"
    if not service and kind == "diy":
        service = ""
    return {"outcome": kind, "job": job, "service": service, "first_step": first, "plan": plan}


def main():
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    people, putoff, actual, agent = [], [], Counter(), Counter()
    for code, profile, rents, jobs, put in PEOPLE:
        rows = []
        for text, did, kind in jobs + [(p, None, None) for p in put]:
            key = f"{code}|{text}"
            if key not in cache and PARTIAL:      # layout testing only: skip what isn't cached yet
                continue
            if key not in cache:
                try:
                    t = G.run_turn(text)
                except Exception as e:  # noqa: BLE001  (quota): keep what we have, re-run later
                    print(f"stopped at {key}: {str(e)[:120]}")
                    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
                    sys.exit(1)
                cache[key] = {**outcome(t, rents, text), "provider": t.provider}
                CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
                print(f"{key}: {cache[key]['outcome']} | {cache[key]['service'] or cache[key]['first_step'][:50]}")
            res = dict(cache[key])
            row = next((g for g in G.GUIDE.values() if g["job"] == res["job"]), None)
            if row and res["outcome"] == "diy":     # the job guide (rules) says what to check, and who to call if it fails
                res["fallback"] = row["uc_service"]
                res["n_steps"] = len([s for s in row["diy_steps"].split("|") if s.strip()])
            if did is None:
                putoff.append({"code": code, "text": text, "agent": res})
            else:
                rows.append({"text": text, "actual": did, "actual_kind": kind, "agent": res})
                actual[kind] += 1
                agent[res["outcome"]] += 1
        people.append({"code": code, "profile": profile, "jobs": rows})
    used = Counter(cache[f"{c}|{t}"]["provider"] for c, _, _, jobs, put in PEOPLE for t in [j[0] for j in jobs] + put
                   if f"{c}|{t}" in cache)
    out = {"people": people, "putoff": putoff, "n_jobs": sum(len(p["jobs"]) for p in people), "providers": dict(used),
           "tally": {"actual": dict(actual), "agent": dict(agent)},
           "model": sorted({v["provider"] for v in cache.values()}), "prompt": G.PROMPT_VERSION}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("actual:", dict(actual), "| agent:", dict(agent), "| models:", out["model"])


if __name__ == "__main__":
    main()
