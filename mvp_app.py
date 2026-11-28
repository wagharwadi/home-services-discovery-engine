"""Ghar Next: what does your home need next? (step 9 MVP, a concept for Urban Company's app)

One guided flow, from the moment the first booking is done: a 60-second home check, the agent at work, your next 90
days, "something broke?", a replay of the 6 interviewees' real jobs, and the proof. The page (web_next/) is a Streamlit
custom component; it sends requests here and Python answers with the tested agent (ghar_plan.py, ghar_core.py).
The AI only reads the customer's words; rules decide. Never books, messages anyone, acts on an account, scrapes UC or
quotes prices. Run locally: streamlit run mvp_app.py      Cloud: set GEMINI_API_KEY as a secret.
"""
import csv
import datetime
import json
import os
import re
import tempfile
from pathlib import Path

import streamlit as st

os.environ.setdefault("LLM_MIN_GAP", "1.5")      # light app traffic; batch jobs keep their own gap

import ghar_plan as P  # noqa: E402

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web_next"
SESSION_CAP, DAILY_CAP = 16, 150                 # protect the free AI quota (the engine has its own caps)

st.set_page_config(page_title="Ghar Next: what does your home need next?", page_icon=":material/home_repair_service:",
                   layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
header[data-testid="stHeader"], footer, [data-testid="stToolbar"] {display:none !important}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {background:#fff}
.block-container, [data-testid="stMainBlockContainer"] {padding:0 !important; max-width:100% !important}
</style>""", unsafe_allow_html=True)


@st.cache_data
def static_files(version: float):
    def pct(vals):
        v = [x for x in vals if x != ""]
        return f"{100 * sum(x == 'True' for x in v) / max(len(v), 1):.0f}%"
    rows = list(csv.DictReader((ROOT / "data" / "ghar_eval_results_v2.csv").open(encoding="utf-8")))
    safety = [r["safety_first_ok"] for r in rows if r["safety_first_ok"] != ""]
    metrics = {"final_ok": pct([r["final_ok"] for r in rows]), "agent_ok": pct([r["agent_ok"] for r in rows]),
               "diy_first": pct([r["diy_first_ok"] for r in rows]), "svc_ok": pct([r["svc_ok"] for r in rows]),
               "nudges": sum(r["nudge"] == "True" for r in rows), "limits": sum(r["limits_broken"] == "True" for r in rows),
               "safety": f"{sum(x == 'True' for x in safety)}/{len(safety)}", "n_cases": len({r["id"] for r in rows})}
    replay_f = ROOT / "data" / "replay.json"
    replay = json.loads(replay_f.read_text(encoding="utf-8")) if replay_f.exists() else None
    return ((WEB / "app.css").read_text(encoding="utf-8"), (WEB / "app.js").read_text(encoding="utf-8"), metrics, replay)


def _version() -> float:
    files = [WEB / "app.css", WEB / "app.js", ROOT / "data" / "replay.json", ROOT / "data" / "ghar_eval_results_v2.csv"]
    return max(f.stat().st_mtime for f in files if f.exists())


CSS, JS, METRICS, REPLAY = static_files(_version())


# ------------------------------------------------------------------ quota guard + privacy
def _usage_file() -> Path:
    return Path(tempfile.gettempdir()) / "gharnext_usage.json"


def can_call() -> tuple[bool, str]:
    if st.session_state.calls >= SESSION_CAP:
        return False, "You've reached this session's limit for AI answers (it keeps the free quota alive). Reload later."
    try:
        u = json.loads(_usage_file().read_text())
    except Exception:
        u = {}
    if u.get(str(datetime.date.today()), 0) >= DAILY_CAP:
        return False, "Today's shared AI quota for this demo is used up. Please try again tomorrow."
    return True, ""


def count_call():
    st.session_state.calls += 1
    try:
        f = _usage_file()
        u = json.loads(f.read_text()) if f.exists() else {}
        k = str(datetime.date.today())
        f.write_text(json.dumps({k: u.get(k, 0) + 1}))
    except Exception:
        pass


def scrub(text) -> str:
    """Never send phone numbers or emails to the AI."""
    text = re.sub(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", "[number removed]", str(text or ""))
    return re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email removed]", text)[:600]


def handle(call: dict) -> dict:
    kind, p = call.get("kind"), call.get("payload") or {}
    try:
        if kind == "plan":
            issue = scrub(p.get("issue", "")).strip()
            items = {k: v for k, v in (p.get("items") or {}).items()
                     if k in P.HOME_ITEMS and (v in P.LAST_DONE or v == "today")}
            items = {k: ("lt1m" if v == "today" else v) for k, v in items.items()}
            args = (str(p.get("anchor", "ac")), "rent" if p.get("home") == "rent" else "own", items)
            why = ""
            if issue:
                ok, why = can_call()
                if ok:
                    try:
                        plan = P.build_plan(*args, issue)
                        count_call()
                        return plan
                    except Exception:  # noqa: BLE001  (AI busy or out of quota): the rules-only plan still works
                        why = "The AI that reads your problem is busy right now."
            plan = P.build_plan(*args, "")
            if issue:
                plan["issue_error"] = f"{why} This plan covers your home; ask about your problem again in step 5 in a minute."
            return plan
        if kind == "fix":
            text = scrub(p.get("text", "")).strip()
            if not text:
                return {"error": "Describe the problem first."}
            ok, why = can_call()
            if not ok:
                return {"error": why}
            out = P.fix(text, original=scrub(p.get("original", "")), question=str(p.get("question", ""))[:200])
            count_call()
            return out
        return {"error": "Unknown request."}
    except Exception as e:  # noqa: BLE001
        return {"error": f"The AI service is busy right now ({str(e)[:90]}). Please try again in a minute."}


# ------------------------------------------------------------------ the page
ss = st.session_state
ss.setdefault("responses", {})
ss.setdefault("handled", [])
ss.setdefault("calls", 0)

ghar_next = st.components.v2.component("ghar_next", html="<div></div>", css=CSS, js=JS)
res = ghar_next(key="ghar_next", data={"responses": ss.responses, "replay": REPLAY, "metrics": METRICS},
                on_call_change=lambda: None)
call = getattr(res, "call", None)
if isinstance(call, dict) and call.get("id") and call["id"] not in ss.handled:
    ss.handled = (ss.handled + [call["id"]])[-20:]
    answer = handle(call)
    ss.responses = {**dict(list(ss.responses.items())[-4:]), call["id"]: answer}
    st.rerun()
