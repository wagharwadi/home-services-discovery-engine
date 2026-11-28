"""Ghar Next: the 90-day home plan (rules) + JSON-ready wrappers around the Ghar Fix agent (ghar_core).

Design rule (same as ghar_core): the AI only reads the customer's own words; rules decide what is due, what is held
back and which UC services to name; the customer confirms (nothing is sent anywhere, the calendar is a file).
No-nudge rule: an item is shown as due only if it falls within the 90-day window; everything else is listed as
"held back, not due yet". Services are only named for things the customer said their home has or needs.
"""
from datetime import date, timedelta

import ghar_core as G

WINDOW = 90                              # the metric's window: what's due in the next 90 days
HOME_ITEMS = {                           # tile id -> (label, job_id in data/job_guide.csv)
    "ac": ("AC", "ac_service"),
    "purifier": ("Water purifier", "ro_purifier"),
    "chimney": ("Kitchen chimney", "chimney"),
    "tank": ("Overhead water tank", "water_tank"),
    "sofa": ("Sofa & carpets", "sofa_carpet_clean"),
    "pest": ("Pest control", "cockroaches"),
    "deepclean": ("Bathroom & kitchen deep clean", "bathroom_kitchen_clean"),
    "salon": ("Salon at home", "salon_women"),
}
ANCHORS = {                              # what they just booked -> (label, UC service, home item it resets)
    "ac": ("AC service", "AC & appliance repair", "ac"),
    "clean": ("Deep cleaning", "Cleaning & pest control", "deepclean"),
    "plumbing": ("Plumbing repair", "Electricians, plumbers & carpenters", None),
    "pest": ("Pest control", "Cleaning & pest control", "pest"),
    "salon": ("Salon at home", "Salon for women", "salon"),
}
LAST_DONE = {"lt1m": 15, "1to3m": 60, "3to6m": 135, "6to12m": 270, "over1y": 400, "unsure": None}
LAST_LABEL = {"lt1m": "under a month ago", "1to3m": "1–3 months ago", "3to6m": "3–6 months ago",
              "6to12m": "6–12 months ago", "over1y": "over a year ago", "unsure": "not sure"}


def _every(days: int) -> str:
    return f"about every {round(days / 30)} months" if days >= 60 else f"about every {round(days / 7)} weeks"


def turn_json(t: G.Turn) -> dict:
    """A Ghar Fix agent turn as plain JSON (dates as ISO strings, the calendar file as text)."""
    out = dict(t.out)
    if out.get("due"):
        d = out["due"]
        out["due"] = {"job": d["job"], "days": d["days"], "next": d["next"].isoformat(), "every": d["every"],
                      "ics": G.make_ics(d)}
    return {"out": out, "plan": t.plan, "agent_plan": [x for x in t.agent_plan if x in G.PLAN_TOOLS],
            "fixes": t.fixes, "provider": t.provider, "job_id": t.read.get("job_id", ""),
            "summary": t.read.get("summary", ""), "asked": bool(t.plan) and t.plan[-1] == "ask_one_question"}


def fix(text: str, original: str = "", question: str = "") -> dict:
    return turn_json(G.run_turn(text, original=original, question=question))


def ics_multi(events: list[dict]) -> str:
    stamp = date.today().strftime("%Y%m%d")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Ghar Next concept//EN"]
    for i, e in enumerate(events):
        d = date.fromisoformat(e["next"])
        lines += ["BEGIN:VEVENT", f"UID:gharnext-{d:%Y%m%d}-{i}@gharnext", f"DTSTAMP:{stamp}T000000Z",
                  f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}",
                  f"SUMMARY:Due: {e['label']}", f"DESCRIPTION:{e['why']} Reminder made by Ghar Next.", "END:VEVENT"]
    return "\r\n".join(lines + ["END:VCALENDAR", ""])


def build_plan(anchor: str, home: str, items: dict, issue: str = "", today: date | None = None) -> dict:
    """anchor: key of ANCHORS; home: 'rent' | 'own'; items: {tile id: LAST_DONE key}; issue: free text or ''."""
    today = today or date.today()
    a_label, a_service, a_item = ANCHORS.get(anchor, ANCHORS["ac"])
    due, held, unsure = [], [], []
    for item, bucket in items.items():
        if item not in HOME_ITEMS:
            continue
        label, job_id = HOME_ITEMS[item]
        job = G.GUIDE[job_id]
        interval = int(job["recurring_days"])
        since = 0 if item == a_item else LAST_DONE.get(bucket)
        entry = {"item": item, "label": label, "service": job["uc_service"], "interval": interval,
                 "every": _every(interval), "is_anchor": item == a_item,
                 "landlord": home == "rent" and "landlord" in job["notes"]}
        if since is None:
            nxt = today + timedelta(days=interval)
            entry.update(next=nxt.isoformat(), due_in=interval,
                         why=f"You weren't sure when it was last done. Usually needed {_every(interval)}.")
            unsure.append(entry)
            continue
        due_in = interval - since
        nxt = today + timedelta(days=max(due_in, 0))
        last = "today, by UC" if item == a_item else LAST_LABEL.get(bucket, "")
        entry.update(next=nxt.isoformat(), due_in=due_in,
                     why=f"Last done {last}. Usually needed {_every(interval)}.")
        (due if due_in <= WINDOW else held).append(entry)
    due.sort(key=lambda e: e["due_in"])
    held.sort(key=lambda e: e["due_in"])

    issue_turn = fix(issue) if issue.strip() else None
    # cross-category: UC services the customer needs (due now or for their problem) other than the one just booked
    needed = [e["service"] for e in due if not e["is_anchor"]]
    if issue_turn and issue_turn["out"].get("service"):
        needed.append(issue_turn["out"]["service"]["service"])
    also = [s for s in dict.fromkeys(needed) if s != a_service]

    trace = [{"tool": "read_answers", "by": "rules",
              "text": f"Read your home check: {len(items)} thing{'s' if len(items) != 1 else ''} in your home, "
                      f"{'renting' if home == 'rent' else 'own home'}."}]
    if issue_turn:
        trace.append({"tool": "read_problem", "by": "AI", "text": f"Read your problem: “{issue_turn['summary']}”"})
        for tool in issue_turn["plan"]:
            trace.append({"tool": tool, "by": "rules" if tool != "ask_one_question" else "AI + rules",
                          "text": TRACE_TEXT.get(tool, tool)})
        trace.append({"tool": "rules_check", "by": "rules",
                      "text": "The rules agreed with the AI's plan." if not issue_turn["fixes"]
                      else "The rules corrected the AI's plan: " + "; ".join(issue_turn["fixes"])})
    trace.append({"tool": "due_dates", "by": "rules",
                  "text": f"Checked {len(items)} service interval{'s' if len(items) != 1 else ''}: "
                          f"{len(due)} due in the next {WINDOW} days."})
    trace.append({"tool": "no_nudge", "by": "rules",
                  "text": (f"Held back {len(held)} thing{'s' if len(held) != 1 else ''} not due yet, and suggested "
                           "nothing you didn't mention.") if held else "Suggested nothing you didn't mention."})
    events = [e for e in due + unsure] + [e for e in held if e["is_anchor"]]
    trace.append({"tool": "calendar", "by": "rules",
                  "text": f"Made a calendar file with {len(events)} reminder{'s' if len(events) != 1 else ''}."})
    return {"anchor": {"key": anchor, "label": a_label, "service": a_service},
            "home": home, "due": due, "held": held, "unsure": unsure, "issue": issue_turn, "also": also,
            "trace": trace, "ics": ics_multi(events) if events else "", "today": today.isoformat()}


TRACE_TEXT = {
    "safety_first": "Spotted a hazard, so safety steps come first.",
    "ask_one_question": "One detail decides the job, so it asks you one question.",
    "diy_check": "Checked the job guide: can you do it yourself?",
    "match_uc_service": "A professional is needed, so it named the UC service.",
    "job_brief": "Wrote what to tell the professional and what to ask.",
    "due_date": "This job comes back, so it worked out when.",
    "refuse": "That's outside what it can help with.",
}
