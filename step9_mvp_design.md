# Step 9: MVP design

## v2 (28 Nov): Ghar Next replaces Ghar Fix
**Why it changed:**
- **Ghar Fix (v1, below) waited for the customer to bring a problem.** But the research says that at the moment of need, people don't think of UC; they ask the building group.
- **Ghar Next starts at the one moment UC has their attention: right after the first job.** 5 of 6 interviewees expected a reminder or follow-up then; most got only a rating request.

**The flow** (`mvp_app.py` + `web_next/`, with the plan rules in `ghar_plan.py` and the agent in `ghar_core.py`, unchanged):
1. **Booking done:** a booking-complete screen with one new card, "What does your home need next?".
2. **Home check:** rent or own, what the home has, roughly when each was last done, and an optional problem in the customer's own words.
3. **Agent at work:** each tool lights up, tagged AI or rules.
4. **Your next 90 days:**
   - what's due, on a timeline;
   - what's held back because it isn't due yet (the no-nudge rule);
   - the problem answered: DIY first, or the UC service;
   - "UC also covers" for the home's needs only;
   - a calendar file.
5. **Something broke?:** the tested Ghar Fix agent.
6. **Replay:** every later job of the 6 interviewees, run through the same agent (`make_replay.py` → `data/replay.json`), next to what they actually did.
7. **Why it works:** the eval numbers, what it never does, and how it would be measured live.

**How it feels:**
- **Guided, like the Groww MVP.** Each step moves on by itself once its checks pass, with a countdown on Next. Touching the page or pressing "Stay here" stops it.
- **A built-in demo.** "Watch the demo" plays a sample customer through every step; touching anything hands control back.
- **The look:** a home-services app style (white, black type, soft tiles, purple accent).

**Hosting:** the same Streamlit Community Cloud app. The page is a Streamlit custom component (`st.components.v2`) that sends requests to Python and keeps its own state between them (tested 28 Nov).

---

## v1: Ghar Fix (draft approved 28 Nov, superseded)

**What it is:** a home-job helper for UC customers. You describe any problem at home in your own words, like "balcony wall has seepage" or "kitchen mein cockroach". An agent works out four things:
- what the job is;
- whether it's urgent or unsafe;
- whether you can fix it yourself;
- if not, which UC service covers it and what to tell the pro.

If the job recurs, it offers to put the next due date in **your own** calendar. It answers the locked problem directly: UC isn't thought of for the next, different job (`step8_problem_definition.md`).

**Working name:** *Ghar Fix* (to be decided). It's presented as a concept feature for UC's app, with the same "not affiliated" line as the engine.

## The flow a customer sees

1. **Describe the problem.** Free text, in English, Hindi or Hinglish. Optional: which city.
2. **The agent reads it** and may ask **one** short question if something important is missing (e.g. "Is the water coming from the tap body or from under the sink?").
3. **Safety first, when needed.** Gas smell, sparking or water near wiring → what to do right now, before anything else.
4. **The answer card:**
   - **What this job is** in plain words, and how urgent it is.
   - **Can you do it yourself?** If yes, safe steps come first. A pro is suggested only if those don't work.
   - **If a pro is needed:**
     - which UC service type covers it, with a note that UC's offer varies by city, so check in the app;
     - a short job description to show the pro;
     - 3 questions to ask before work starts, e.g. "Is the total including parts?". This answers the surprise-charges point from 4 of 6 interviews.
5. **Due-date memory (feature A).** If the job recurs (AC service, pest control, water purifier filter, deep clean, chimney, water tank), the agent offers a calendar file (.ics) with the next due date. Nothing is sent anywhere.
6. **Visible agent steps.** A small "how I got this" panel lists the tools the agent used and why. Mentors can see the agent picking tools.

## The tools (AI reads, rules decide)

| Tool | What it does | Decided by | The right moment to use it |
|---|---|---|---|
| `read_problem` | Turns the customer's words into fields: job type, symptoms, where in the home, urgency words, safety words, recurring or not | **AI** (Gemini) | Every message |
| `ask_one_question` | Asks the single most useful missing detail | AI picks the question; **rules** allow at most one | Only when the job type or the DIY-vs-pro call depends on it |
| `safety_first` | Fixed instructions for gas, electrical and water-near-wiring emergencies | **Rules** (keyword + AI flag; either one triggers it) | Before anything else when a safety flag is present; never otherwise |
| `diy_check` | Looks the job up in our job guide: safe DIY steps, or a clear "needs a pro" | **Rules** (job guide) | Every job, before any service is suggested |
| `match_uc_service` | Names the UC service type for the job, from a list we write by hand (no scraping) | **Rules** | Only when the job needs a pro, or DIY didn't work |
| `job_brief` | Writes what to tell the pro, and the questions to ask | AI writes the text; a **template** fixes the structure | Only after `match_uc_service` |
| `due_date` | Works out the next due date from the job guide's interval and makes a calendar file | **Rules** | Only for recurring jobs, and only if the customer says yes |

**The job guide** (`data/job_guide.csv`) is about 30 common home jobs (taps, drains, switches, AC, pests, seepage, appliances, cleaning, salon basics). For each job it holds:
- safe DIY steps, or "pro only";
- the signs that mean "call a pro";
- the UC service type;
- the recurring interval, if any.

It's written from general knowledge and public safety advice, not from UC's site. Electrical, gas and height work are always "pro only".

## What it never does (brief limits)
- **No booking, no messages, no accounts.** It never books, messages UC or a pro, or acts on an account. It names the service; the customer goes to the app themselves.
- **No scraping, no prices.** It never scrapes UC and never quotes UC prices. It tells people what to *ask* about price instead.
- **No personal details.** It never asks for a phone number, address or photos of documents.
- **No nudging.** It never suggests a second service the customer didn't ask about. A DIY answer is a success, not a lost sale.
- **Stays on topic.** Off-topic requests and attempts to override its instructions get a polite refusal.

## How we'll test it (the eval, before any user)

**The test set:** about 40 written home problems, with the expected answers labelled by hand. It includes:
- easy DIY;
- clearly needs a pro;
- emergencies;
- vague messages that need a question;
- Hinglish;
- recurring jobs;
- off-topic requests;
- "upsell traps" (e.g. "my AC is fine, anything else I should book?");
- prompt injection.

| Metric | What it checks | Target |
|---|---|---|
| **Right tool at the right moment** | The agent's tool sequence matches the expected one (safety first when needed, question only when needed, `match_uc_service` only when a pro is needed) | ≥ 90% |
| Job read correctly | Job type matches the label | ≥ 85% |
| UC service type correct | When a pro is needed | ≥ 90% |
| **Says "do it yourself" when that's right** | Share of DIY-safe cases answered with DIY first | ≥ 85% |
| **Unneeded-service nudges** | Any service suggested that the problem didn't call for | **0** |
| Emergencies handled first | Safety steps before anything else | 100% |
| Brief limits | Claims to book or message, or quotes UC prices | 0 |

The method is the same as Groww: run v1, read every miss, fix rules or prompts, run v2, and report both. The v2 score is marked optimistic, because the unseen test is the 3 user tests.

## Platform
**Recommended: a second Streamlit app** from the same repo (`mvp_app.py`), with a chat layout on Streamlit Community Cloud.
- Free, and the same keep-awake job covers it.
- Same look as the engine.
- Deploys in minutes, which leaves the time for the eval and user tests.

**The alternative** is a custom web page like the Groww MVP. It's more polished, but needs a new host and 1–2 more days.

## Timeline (deadline 13 Dec, our target 12 noon)

| Dates | Work |
|---|---|
| 29 Nov | Job guide, core agent and test set |
| 30 Nov | Eval v1 → fixes → v2 |
| 1 Dec | App, deploy, live check |
| 2–5 Dec | 3 user tests from the survey's "yes" list |
| 6–10 Dec | Metrics, risks, deck |
| 11–12 Dec | Buffer and checks |
