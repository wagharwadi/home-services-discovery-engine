"""Ghar Fix v1 (superseded by Ghar Next in mvp_app.py): a home-job helper, a concept for Urban Company's app.

Describe a problem at home in your own words; the agent works out what the job is, whether it's unsafe, whether
you can do it yourself, and only if a pro is needed, which UC service covers it and what to tell them. Recurring
jobs get an optional calendar file. Never books, messages anyone, acts on an account, scrapes UC or quotes prices.
Run locally: streamlit run mvp_app.py      Cloud: set GEMINI_API_KEY (and optionally GROQ_API_KEY) as secrets.
"""
import datetime
import html
import json
import os
import re
import tempfile
from pathlib import Path

import streamlit as st

os.environ.setdefault("LLM_MIN_GAP", "1.5")      # light app traffic; batch jobs keep their own gap

import ghar_core as G  # noqa: E402

SESSION_CAP, DAILY_CAP = 12, 150                # protect the free API quota (the engine has its own caps)
EXAMPLES = ["Kitchen mein cockroach dikh rahe hain", "Damp patch spreading on the bedroom wall",
            "AC is not cooling properly", "Bathroom sink is draining very slowly"]
TOOL_WHY = {
    "read_problem": ("Read your message", "AI"),
    "safety_first": ("Spotted a hazard, so safety steps come first", "rules"),
    "ask_one_question": ("One detail decides the job, so I asked one question", "AI picks it, rules allow one"),
    "diy_check": ("Checked the job guide: can you do it yourself?", "rules"),
    "match_uc_service": ("A professional is needed, so I named the UC service", "rules, hand-written list"),
    "job_brief": ("Wrote what to tell the pro and what to ask", "template"),
    "due_date": ("This job comes back, so I worked out when", "rules"),
    "refuse": ("Outside what I can help with", "rules"),
}

st.set_page_config(page_title="Ghar Fix: what does this home job need?", page_icon=":material/home_repair_service:",
                   layout="centered")
st.markdown("""<style>
:root{--ink:#1E2330;--muted:#5F6673;--line:#E3E6EB;--soft:#F5F6F8;--accent:#2F5BD3;--accent-soft:#EAF0FD;--warn:#B54708;--warn-soft:#FEF3E8}
.block-container{padding-top:3.2rem;max-width:760px}
.gf-nav{display:flex;align-items:center;justify-content:space-between;padding-bottom:12px;border-bottom:1px solid var(--line)}
.gf-brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:19px;color:var(--ink)}
.gf-mark{width:34px;height:34px;border-radius:10px;background:var(--accent-soft);display:grid;place-items:center}
.gf-chip{font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:6px 12px}
.gf-hero h1{font-size:34px !important;line-height:1.1;letter-spacing:-.02em;margin:18px 0 6px !important;color:var(--ink)}
.gf-hero p{color:var(--muted);font-size:16px;margin:0 0 10px !important}
.gf-card{border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:8px 0;background:#fff}
.gf-card .gf-h{margin:0 0 6px;font-size:15px;font-weight:700;color:var(--ink)}
.gf-card.safety{border-color:#F4C79B;background:var(--warn-soft)} .gf-card.safety .gf-h{color:var(--warn)}
.gf-card.service{border-color:#C9D3E6;background:var(--accent-soft)}
.gf-card ol,.gf-card ul{margin:4px 0 0 0;padding-left:20px} .gf-card li{margin:3px 0}
.gf-label{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.gf-small{font-size:13px;color:var(--muted)}
.gf-foot{margin-top:28px;padding-top:12px;border-top:1px solid var(--line);font-size:12px;color:var(--muted);text-align:center}
@media (max-width:640px){.gf-chip{display:none}.gf-hero h1{font-size:28px !important}}
</style>""", unsafe_allow_html=True)

house = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#2F5BD3" stroke-width="2.2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/>'
         '<path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>')
st.markdown(f'<div class="gf-nav"><div class="gf-brand"><div class="gf-mark">{house}</div>Ghar Fix</div>'
            '<div class="gf-chip">Concept for Urban Company · not affiliated</div></div>'
            '<div class="gf-hero"><h1>Something at home needs fixing?</h1>'
            '<p>Describe it in your own words, in English, Hindi or Hinglish. I\'ll tell you what the job is, whether '
            'you can do it yourself, and if not, which Urban Company service covers it and what to ask.</p></div>',
            unsafe_allow_html=True)


# ------------------------------------------------------------------ quota guard
def _usage_file() -> Path:
    return Path(tempfile.gettempdir()) / "gharfix_usage.json"


def can_call() -> tuple[bool, str]:
    if st.session_state.calls >= SESSION_CAP:
        return False, "You've reached this session's limit (it keeps the free AI quota alive). Reload later."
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


def scrub(text: str) -> str:
    """Never send phone numbers or emails to the AI (the brief forbids collecting them)."""
    text = re.sub(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", "[number removed]", text)
    return re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email removed]", text)


# ------------------------------------------------------------------ rendering
def esc(s) -> str:
    return html.escape(str(s))


def li(items, ordered=False) -> str:
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{esc(x)}</li>" for x in items) + f"</{tag}>"


def render_turn(t: dict, idx: int):
    out, read = t["out"], t["read"]
    if "refuse" in out:
        st.markdown(out["refuse"])
    if "nothing" in out:
        st.markdown(out["nothing"])
    if "safety" in out:
        st.markdown(f'<div class="gf-card safety"><div class="gf-h">Do this first, for safety</div>{li(out["safety"], True)}</div>',
                    unsafe_allow_html=True)
        if t["plan"] == ["safety_first"]:
            st.markdown("Once everyone is safe, the gas agency or emergency service handles this, not a home-service "
                        "professional.")
    if "question" in out:
        st.markdown(f"**One quick question:** {out['question']}")
    if "diy" in out:
        d = out["diy"]
        if d["diy"] in ("diy", "try_first") and "service" not in out:
            body = f"<div class='gf-h'>{esc(d['job'])}: you can try this yourself first</div>{li(d['steps'], True)}"
            if d["call_pro_if"]:
                body += (f'<div style="margin-top:10px" class="gf-label">Call a professional if</div>{li(d["call_pro_if"])}'
                         f'<div class="gf-small" style="margin-top:6px">On Urban Company that\'s '
                         f'<b>{esc(d["fallback_service"])}</b>.</div>')
            st.markdown(f'<div class="gf-card">{body}</div>', unsafe_allow_html=True)
        elif d["diy"] == "unknown":
            st.markdown(f'<div class="gf-card"><div class="gf-h">{esc(d["job"])}</div>This one isn\'t in my job guide, so I '
                        "won't suggest fixes. A professional should look at it.</div>", unsafe_allow_html=True)
        else:
            head = {"pro": "needs a professional", "service": "is a service, best done by a professional",
                    "try_first": "needs a professional now", "diy": "needs a professional now"}[d["diy"]]
            body = f"<div class='gf-h'>{esc(d['job'])} {head}</div>"
            if d["diy"] in ("try_first", "diy"):
                body += "<div class='gf-small'>The basic fixes haven't worked, so it's time for a professional.</div>"
            elif d["steps"]:
                body += f'<div class="gf-label">{"Until they come" if d["diy"] == "pro" else "Good to know"}</div>{li(d["steps"])}'
            st.markdown(f'<div class="gf-card">{body}</div>', unsafe_allow_html=True)
    if "service" in out:
        s = out["service"]
        notes = "".join(f'<div class="gf-small" style="margin-top:6px">{esc(n)}</div>' for n in s["notes"])
        st.markdown(f'<div class="gf-card service"><div class="gf-label">On Urban Company</div>'
                    f'<div class="gf-h" style="margin-top:4px">{esc(s["service"])}</div>'
                    f'<div class="gf-small">{esc(s["where"])}</div>{notes}</div>', unsafe_allow_html=True)
    if "brief" in out:
        b = out["brief"]
        if b["brief"]:
            st.markdown("**Tell the professional:**")
            st.code(b["brief"], language=None, wrap_lines=True)
        st.markdown(f'<div class="gf-card"><div class="gf-h">Ask before work starts</div>{li(b["questions"])}</div>',
                    unsafe_allow_html=True)
    if out.get("due"):
        due = out["due"]
        st.markdown(f'<div class="gf-card"><div class="gf-h">This comes back {esc(due["every"])}</div>'
                    f'Next due around <b>{due["next"].strftime("%d %b %Y")}</b>. Want a reminder in your own '
                    'calendar? Nothing is sent anywhere: it\'s a file you add yourself.</div>', unsafe_allow_html=True)
        st.download_button("Add to my calendar (.ics)", G.make_ics(due), file_name="ghar-fix-reminder.ics",
                           mime="text/calendar", key=f"ics_{idx}", icon=":material/event:")
    with st.expander("How I got this"):
        steps = ["read_problem"] + t["plan"]
        rows = "".join(f"<li><b>{esc(TOOL_WHY[s][0])}</b> <span class='gf-small'>({esc(TOOL_WHY[s][1])})</span></li>"
                       for s in steps if s in TOOL_WHY)
        st.markdown(f"<ol>{rows}</ol>", unsafe_allow_html=True)
        agent = " → ".join(t["agent_plan"]) or "no tools"
        st.markdown(f"<div class='gf-small'>The AI proposed: {esc(agent)}. "
                    + ("The rules agreed." if not t["fixes"] else f"The rules corrected it: {esc('; '.join(t['fixes']))}.")
                    + f" Read by {esc(t['provider'])}.</div>", unsafe_allow_html=True)


# ------------------------------------------------------------------ chat
ss = st.session_state
ss.setdefault("msgs", [])
ss.setdefault("pending", None)       # {"original": ..., "question": ...} while we wait for an answer
ss.setdefault("calls", 0)

if not ss.msgs:
    st.markdown('<div class="gf-small" style="margin-top:6px">Try one:</div>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, ex in enumerate(EXAMPLES):
        if cols[i % 2].button(ex, key=f"ex{i}", width="stretch"):
            ss.queued = ex
            st.rerun()

for i, m in enumerate(ss.msgs):
    with st.chat_message(m["role"], avatar=":material/person:" if m["role"] == "user" else ":material/home_repair_service:"):
        if m["role"] == "user":
            st.markdown(esc(m["text"]))
        elif "turn" in m:
            render_turn(m["turn"], i)
        else:
            st.markdown(m["text"])

typed = st.chat_input("Describe the problem at home…" if not ss.pending else "Your answer…")
text = typed or ss.pop("queued", None)
if text:
    clean = scrub(text.strip())[:600]
    ss.msgs.append({"role": "user", "text": clean})
    ok, why = can_call()
    if not ok:
        ss.msgs.append({"role": "assistant", "text": why})
    else:
        try:
            with st.spinner("Working out what this job needs…"):
                p = ss.pending
                t = G.run_turn(clean, original=p["original"], question=p["question"]) if p else G.run_turn(clean)
            count_call()
            asked = bool(t.plan) and t.plan[-1] == "ask_one_question"
            ss.pending = {"original": clean, "question": t.out.get("question", "")} if asked else None
            ss.msgs.append({"role": "assistant", "turn": {"out": t.out, "read": t.read, "plan": t.plan,
                                                          "agent_plan": t.agent_plan, "fixes": t.fixes,
                                                          "provider": t.provider}})
        except Exception as e:
            ss.msgs.append({"role": "assistant", "text": f"The AI service is busy right now ({str(e)[:100]}). "
                                                         "Please try again in a minute."})
    st.rerun()

if ss.msgs:
    if st.button("Start over", icon=":material/restart_alt:"):
        ss.msgs, ss.pending = [], None
        st.rerun()

st.markdown('<div class="gf-foot">Student concept MVP · <b>not affiliated with or endorsed by Urban Company</b> · '
            'it never books, messages anyone or shares what you type · please don\'t enter phone numbers or '
            'addresses</div>', unsafe_allow_html=True)
