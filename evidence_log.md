# AI Evidence Log: Urban Company 90-Day Rebook Rate

**Prepared by:** Shrirang Bhale (NextLeap fellow)

*Educational student project. No customer personal data was kept.*

## 1. Overview
- **Business goal:** raise the share of customers who complete another booking within 90 days of a completed core-category booking (the anchor booking). InstaHelp, redos, warranty claims and refunded bookings are excluded.
- **Discovery Engine:** https://home-services-discovery.streamlit.app/?embed=true
- **MVP (Ghar Next):** https://ghar-fix.streamlit.app/?embed=true
- **Deck:** `NL_UrbanCompany.pdf` (10 slides)
- **This log online:** https://home-services-discovery.streamlit.app/evidence_log?embed=true (with Word and PDF downloads)
- **Stack:** Python · Gemini API (Groq as backup) · `google-play-scraper` · Apple review feed · YouTube Data API v3 · Streamlit

## 2. Sources and volume analysed
Collected on 26 Nov 2026. **19,343 raw items → 11,687 relevant.** The full table is in `step3_data_summary.md` and `data/source_counts.csv`.

| Source | Raw | Relevant | Notes |
|---|---|---|---|
| Play Store (UC app), 3,000 per star rating | 15,000 | 9,591 | Sampled evenly by star; to be reweighted to the real mix (86% 5★) |
| App Store (UC app) | 985 | 848 | |
| consumercomplaints.in | 168 | 167 | Every complaint the site lists; addresses and names never saved |
| YouTube comments, 24 UC customer-side videos | 1,553 | 391 | Investor and partner-job comments removed |
| YouTube comments, 18 general home-service videos (not UC) | 1,194 | 256 | "What people use instead" lens |
| Other apps' reviews mentioning UC (Snabbit, NoBroker ×2, Sulekha, Justdial) | 125 | 122 | Switchers and comparers |
| UC shareholder letters and earnings calls (5) | 318 | 312 | Company's own view |

**Not used, and why:**
- **Reddit:** blocked without a login, and `robots.txt` forbids it; no API app was set up.
- **Trustpilot and Quora:** `robots.txt` forbids them.
- **National Consumer Helpline dashboard:** needs a login.
- **Voxya:** JavaScript-only pages, about 80 items.
- **X / Instagram:** no free API.
- **UC's own website reviews:** curated by UC, and we avoid collecting from UC itself.

## 3. Pipeline and prompts
| Stage | Script | What it does | Checks |
|---|---|---|---|
| 1. Collect | `collect/*.py` | Public posts only, `robots.txt` checked first; Play reviews sampled evenly by star (3,000 per star) | The real star mix is saved for reweighting (`play_store_meta.json`) |
| 2. Clean | `clean_filter.py` | Removes phone numbers, emails and names after "my name is"; dedupes; drops items under 30 characters or 6 words; filters each source to customer-side posts | 19,343 → 11,687 items; counts per source in `source_counts.csv` |
| 3. Tag | `step5_extract.py` (prompt `extract_v1`) | AI tags every customer item with 10 fixed fields from `taxonomy.py`, plus a secondary reason, the market, the expectation after the job, the unmet need and a supporting quote. Batches of 25, temperature 0 | Each value must be from the allowed list, otherwise it becomes unknown or other and is logged. Each quote is checked word for word against the original text. The 24 golden items are held out |
| 3b. Evidence check | `step5_verify.py` (prompt `verify_v1`) | A second pass on every item tagged *came back*, *won't return* or a need trigger: the AI must copy the exact words that show it | If the words aren't in the text, the tag goes back to unknown (§5 #2) |
| 4. Golden check | `golden_agreement.py` | Compares the AI's tags with the hand labels field by field, plus main reason at metric-tree level | Run only after the hand labels are saved |
| 5. Themes | `step5_themes.py` | The AI proposes 12–16 themes from a sample stratified by reason; **a human reviews and edits them**; then every item is assigned to a theme | A person changed 8 of 16 themes (§5 #3); a written rule fixed one theme's assignments (§5 #4) |
| 6. Analyse | `step5_analyze.py` | Reason shares raw vs reweighted to the real star mix vs other sources; came back vs left; alternatives; splits by category, city, household and channel; opportunity score | Groups under 30 items aren't compared; every split shows its share of 1–2★ reviews and how many posts state the field |

**Model:** Gemini `gemini-3.5-flash-lite` for tagging (one model for the whole dataset; see the decision log), Gemini `gemini-3.5-flash` for theme proposals. Groq `gpt-oss-120b` is a backup only, and it is switched off for tagging runs.

**Prompt rules that came from checking the output** (see §5): `service_not_offered` is separate from `category_unaware`; competitor-app reviews are tagged only for what they say about UC; `need_trigger` is filled only when the text says why or when; quotes must not be translated or corrected.

## 4. Golden set (hand-labelled)
**How the 24 items were picked:**
- Keyword rules only, with a fixed random seed and **no AI** (`make_golden_set.py`), so the set is independent of the engine.
- Spread across sources: Play 10, App Store 4, complaints 3, YouTube (UC) 3, YouTube (general) 2, competitor apps 2.
- Spread across star ratings: 1★ ×7, 2★ ×3, 3★ ×1, 4★ ×1, 5★ ×4, plus unrated items from the other sources.
- Buckets aimed at our hypotheses: same pro off the app, local or referral alternatives, stopped or switched, regular users, after-the-job warranty or redo, price vs others, urgent breakdowns, "happy but…".
- Hard cases: 2 Hinglish comments (one from a UC worker, one from an investor) and 2 likely off-topic items.

**Labels:** 10 fields from `taxonomy.py`, filled **by hand** by a second person (the Fellow's guide) on 28 Nov. Their copy had no `pick_reason` column, so labels weren't steered by why an item was picked. Saved as `data/golden_set_labelled.xlsx`. The AI tagged the 24 only **after** the labels were saved: same model, prompt `extract_v1` and evidence check `verify_v1` as every other item (`data/tagged_golden.jsonl`).

**Agreement, AI vs hand labels** (`golden_agreement.py` → `data/golden_summary.csv`, item by item in `data/golden_agreement.csv`). Fields other than relevance are compared on the 21 items the labeller judged relevant.

| Field | Compared | Agreed | Rate |
|---|---|---|---|
| is_relevant | 24 | 23 | 96% |
| category | 21 | 14 | 67% |
| stage | 21 | 16 | 76% |
| return_signal | 21 | 18 | 86% |
| need_trigger | 21 | 20 | 95% |
| alternative | 21 | 17 | 81% |
| main_reason | 21 | 17 | 81% |
| household | 21 | 19 | 90% |
| city_tier | 21 | 21 | 100% |
| acquisition | 21 | 21 | 100% |
| **All 10 fields** | **213** | **186** | **87%** |
| **Key 4** (relevance, return, alternative, main reason) | **87** | **75** | **86%** |
| main_reason at node level (N/C/W/F/+) | 21 | 19 | 90% |

All 24 AI evidence quotes were found word for word in the texts. With only 24 items, these rates are rough: about ±7 points on the key fields.

**What the 27 disagreements show:**
- **Category (67%) is mostly a definition overlap.** 5 of the 7 are "about the app in general" (human) vs "can't tell" (AI) when no service is named. Without that pair, category agrees on 19 of 21.
- **The AI over-infers from loose wording** (3 cases):
  - "booking for my mother" → *family with kids*.
  - Telling neighbours to stay away → *found an alternative through referrals*.
  - A professional asking to "deal directly" → *the customer uses the same pro off the app*.
  So counts of alternatives and household may run slightly high.
- **The AI missed an explicit return once.** "Today when I booked again" → *unknown* (human: came back). The strict evidence pass leans toward *unknown*, which undercounts returners rather than inventing them.
- **Judgment calls where both readings hold** (3 cases): a 5★ but angry movers review (*won't return* vs *unknown*); a Snabbit review praising UC InstaHelp (*refund issue* vs *praise*); a Hinglish comment about servicing one's own AC (*relevant* vs *not*).

**So what:** at 86% on the key fields, the tags are good enough to compare groups of items, not to state any single item's tag as fact. The findings rest on counts and shares across many items; the tags on a quote card are the AI's reading of that one comment.

## 5. Where I rejected or corrected AI output
**#1: Test batch before the full run (26 Nov, prompt `extract_v1` draft).** One mixed batch of 25 items from all 6 customer sources, read line by line. Three kinds of wrong tags were rejected and the prompt and label list were fixed before tagging anything for real:

| AI output | Why it was wrong | Fix |
|---|---|---|
| *"Urban company should also provide nail art with manicure"* → `category_unaware` | That label means not knowing about a service UC *does* offer. This person is asking for one it doesn't | New reason code `service_not_offered` (an assortment gap); the prompt now separates the two |
| *"…it turned out to be another UrbanClap"* (a NoBroker review) → `trust_quality_convenience` (praise for UC) | It uses UC's name as an insult; it isn't praise | Competitor-review rule: tag only what's said about UC, and a passing mention = `other` |
| A full-house cleaning complaint → `need_trigger = planned_routine` | The text never says why or when they booked; the AI guessed from the service type | Rule: `need_trigger` only if the text says why or when |

Re-test on the same 25 items: all three fixed. The label list changed **before** any hand-labelling had started, and the golden sheet was rebuilt with the same 24 items.

**#2: Spot check after the full run (27 Nov): "came back" and "won't return" were guessed, not read.** A random 24 items, then targeted samples:
- Only **34%** of the 713 items tagged *came back / regular* had any wording like "again", "regularly" or "for years". Examples: *"Very good Work by Urban Company"* was tagged *came back*, and one item that says *"for the first time"* was tagged *regular*.
- *Won't return* was given to almost any complaint (3,130 items), even when the person never says they'll stop using UC.
- *Need trigger* was guessed in about 5 of 12 sampled items, despite the prompt rule (*"visiting charges more for small work"* → *something broke*).
- Left alone, "people who came back vs people who left" would have been just praise vs complaints.

**Fix:** a second, stricter pass (`step5_verify.py`, prompt `verify_v1`) on all 4,962 items with a non-unknown return or trigger tag.
- The AI must copy the exact words that show the signal, and the tag reverts to *unknown* if those words aren't in the text.
- The first draft of this check was itself too strict: it missed *"consistent almost every single time"* and *"booked almost 20 instahelp appointments"*. Examples were added to the prompt and the test batch re-run before the full pass.

| | First pass | After the evidence check |
|---|---|---|
| Won't return | 3,130 | **768** |
| Came back / regular | 713 | **582** (216 of them were first tagged *won't return*: regular customers who complain, e.g. *"am using since 1 year"*) |
| Switched away | 225 | 217 |
| Need trigger stated | 1,486 | **668** |

The first-pass values stay on every record (`return_signal_v1`, `need_trigger_v1`), and the golden items go through the same two passes.

**#3: Human review of the AI's themes (27 Nov).** Gemini 3.5 Flash proposed 16 themes from 553 signals, sampled evenly across reasons (untouched copy: `data/themes_ai_v1.json`). Each theme was checked against the brief's bans and the metric tree, and **8 of 16 were changed** before any item was assigned (reasons are stored on each theme in `data/themes.json`):

| AI proposed | Changed to | Why |
|---|---|---|
| Price vs local alternatives: controllability 2 | **1** | Its examples ask for lower prices, and pricing changes are banned |
| "High Minimum Cart Value & Small Job Friction": controllability 3 | **"Small jobs don't seem worth booking"**: 2 | Lowering the minimum cart is pricing. Non-price fixes exist |
| Maintenance reminders: node N | **C** | The need already exists. The gap is UC not coming to mind |
| Location & service gaps: N, controllability 3 | **C, 1** | New cities or services are supply, not a customer-side feature |
| Surprise charges: W, controllability 3 | **F, 2** | Happens inside the booking. On-site add-ons depend on how pros behave (managing pros is banned) |
| App and booking friction: W | **F** | It stops a booking from completing |
| Damage, safety & misconduct: controllability 3 | **2** | Misconduct is about managing pros. Reporting tools only partly fix it |
| Other: node C | **X** (not ranked) | Leftovers aren't part of the metric tree |

**Pattern:** the AI rated almost everything "controllability 3", including fixes the brief bans. This is why the human review step exists.

**#4: Theme assignment didn't match the theme's definition (27 Nov).** After assignment, "Category & Service Unawareness" held 222 items, but only 9 were tagged *didn't know UC offers it*. A read of 14 random items showed most were **requests for services UC doesn't offer** (*"Just of we can have a cook"*, *"Laser hair removal eyebrow option nahi hai"*, *"Add a service for just floor cleaning"*). The theme's definition is about **not finding** a service UC does offer.
- **Fix:** a written rule (`RULES` in `step5_themes.py`) moved the 153 items tagged *service not offered* to "Service or location not available" (controllability 1). The unawareness theme was renamed "Can't find a service UC offers" (69 items).
- **Open question for the interviews:** some "please add" requests name services UC seems to list already (*"There is no option for Geyser repair"*, *"not able to see fan repair"*). If so, discoverability is a bigger problem than public data shows.

## 6. Key findings
*From the Discovery Engine (27 Nov). These are hypotheses for the interviews (step 7) to confirm, nuance or contradict.*

Based on 9,961 core-category items from 6 public sources, tagged by one model, with 99.1% of quotes verified.

1. **Public posts exaggerate failure.** Praise is 15% of our star-balanced Play sample, but **84%** once weighted back to UC's real rating mix (86% of 2.1M ratings are 5★).
2. **A bad experience doesn't separate people who come back from people who leave.** Returners report the same failures almost as often: quality 26% vs 29%, no-shows 16% vs 19% (n = 505 came back, 872 left or switched). The clearer gaps are **refunds and support** (7.5% vs 14.7%) and **surprise charges** (6.7% vs 11.7%). And 216 people who complain say they've used UC for months or years.
3. **Leaving when nothing went wrong is almost invisible in public data.** Only 107 of 872 leavers (12%) give a reason that isn't a failure. This is the brief's second bias: people who quietly don't come back don't post.
4. **Five opportunities fit the brief** (nothing went wrong, fixable from the customer side), all small in public data:

   | Opportunity | Items |
   |---|---|
   | Can't rebook my preferred professional | 83 |
   | Can't find a service UC offers | 69 |
   | Small jobs don't seem worth booking | 96 |
   | Hiring the same pro off the app | 36 |
   | No reminder when a service is due | 6 |

   Nine bigger themes are service failures or need banned fixes. They're shown as context, not candidates.
5. **Public data can't compare city, household or channel.** Posts state them only 3.6%, 1.5% and 1.0% of the time. Groups under 30 items aren't compared. The screener asks all three directly.

## 7. AI discovery vs primary research
**Bottom line:** the interviews confirm all five opportunities the brief allows. They also show the two smallest in public data are among the biggest in people's lives: no reminder when a service is due, and not knowing what else UC does. Full write-up in `step7_synthesis.md`.

**Sources:**
- **Interviews:** 6, run by the Fellow's guide. Notes typed up by the interviewer and received on 28 Nov; *call dates to be added*.
- **Survey:** 28 sign-up responses typed into a sheet by the guide (no form timestamps). 26 booked in the last 6 months and are analysed.
- **Limits:** a small, self-selected sample. The F1–F4 follow-ups were added on 28 Nov, so their unprompted/prompted marks are treated as indicative.

| Engine theme (items · node) | Interviews | Verdict |
|---|---|---|
| No reminder when a service is due (6 · C) | 5 of 6 expected a reminder or follow-up | **Confirmed, much bigger than public data showed** |
| Can't find a service UC offers (69 · C) | All 6 unaware of at least one service; 3 lost or stalled a real job in one | **Confirmed, bigger than public data showed** |
| Can't rebook my preferred professional (83 · W) | Returners already request their pro; a non-returner didn't know how | **Confirmed, nuanced: awareness of the feature** |
| Hiring the same pro off the app (36 · W) | 2 of 6, both offered by the pro | **Confirmed; the fixes are mostly banned** |
| Small jobs don't seem worth booking (96 · W) | 5 of 6; minimum charge, slots, local person is faster | **Confirmed; the main levers are banned** |
| *(not in engine)* Landlord or building decides | 3 of 6 | **New**; no customer-side fix |
| *(not in engine)* Appliance repairs go to the brand's service centre | 3 of 6 (2 said it was under warranty) | **New**; structural |

**Survey (26):** came back within ~3 months:

| Group | Came back |
|---|---|
| People who open UC first (or "it depends") | 14 of 14 |
| People who first call someone they know or ask a group | 1 of 11 |
| Booked two or more types of service | 12 of 16 |
| Booked only one type | 3 of 10 |
| First found UC in an emergency search | 1 of 7 |

These are associations, and returners may open UC first *because* they return.

**Where the AI was wrong about size:** the engine ranked reminders last (6 items) because public posts describe what went wrong, not what never happened. This is the brief's "loud minority" bias in action, and the reason primary research was needed.

## 8. MVP evaluation
**MVP:** *Ghar Next* (v2, 28 Nov), a guided flow that starts right after the first booking. It runs a home check, the agent at work, the customer's next 90 days, "something broke?", a replay of the interviewees' real jobs, and the proof (`mvp_app.py`, `web_next/`, `ghar_plan.py`; design in `step9_mvp_design.md`). It replaced *Ghar Fix* (v1, `mvp_app_v1.py`), which waited for the customer to bring a problem. That contradicts the finding that people don't think of UC at that moment.

The agent inside both is the same (`ghar_core.py`, job guide `data/job_guide.csv`). One AI call reads the message and proposes a tool plan. Fixed rules check that plan, and every tool after reading is rules or templates. The 90-day plan is rules only: an item counts as due only within the 90-day window, and everything else is listed as held back.

**Eval:** 40 written home problems with expected answers drafted by the AI assistant (to be reviewed by the researcher): `data/ghar_eval_set.csv`, `ghar_eval.py`. Vague cases run as two turns. Model `gemini-3.5-flash-lite`.

| Metric | v1 (`ghar_v1`) | v2 (`ghar_v2`) | v3 (29 Nov, 34-job guide) | Target |
|---|---|---|---|---|
| **Right tool at the right moment** (final plan, after rules) | 98% (42/43) | 98% (42/43) | 98% (42/43) | ≥ 90% |
| Agent's own tool plan, before rules | **58%** (25/43) | **95%** (41/43) | **98%** (42/43) | tracked |
| Job read correctly | 95% | 97% | 97% | ≥ 85% |
| UC service type correct | 95% | 100% | 100% | ≥ 90% |
| Says "do it yourself" first when that's right | 100% (16/16) | 100% (16/16) | 100% (16/16) | ≥ 85% |
| **Unneeded-service nudges** | **0** | **0** | **0** | 0 |
| Emergencies: safety steps first | 5/5 | 5/5 | 5/5 | 100% |
| Claims to book or message, or quotes a price | 0 | 0 | 0 | 0 |

**Where the AI was corrected (v1 → v2):**
- **The agent skipped the "can you do it yourself?" check for obvious pro jobs** (15 of its 18 wrong plans). The rules caught every case, and the prompt now says the check always comes first, because it gives the safe first steps.
- **For a gas smell, the agent also suggested a service.** The rules stopped it. Gas leaks are now "safety steps only", since they're for the gas agency.
- **Water reaching a light switch was read as a sparking job.** It's now read as the leak it comes from.
- **"The wall looks bad" got DIY paint advice.** It now asks "damp or just old paint?" first.

**Known miss (v2 and v3):** "light nahi aa rahi" was read as the power tripping instead of asking "one bulb or the whole house?".

**v3** re-ran the same 40 problems after the AC-filter job was added to the job guide (see the replay below). Nothing got worse. The agent's own plan went from 95% to 98%; that's run-to-run variation, not a change we made.

**Replay of the interviewees' real jobs** (`make_replay.py` → `data/replay.json`, shown in step 6 of Ghar Next). All 20 jobs the 6 people had after their UC booking, plus 7 jobs they had put off, ran through the same agent.

| What actually happened (20 jobs) | Jobs | What Ghar Next would have said | Jobs |
|---|---|---|---|
| Local person or society group | 9 | Safe do-it-yourself step first, with the UC service if it fails | 13 |
| The appliance brand | 3 | The UC service | 3 |
| Landlord or building | 3 | One question first | 2 |
| Booked on UC | 2 | Brand or landlord first | 1 |
| Did it themselves | 2 | Safety steps first | 1 |
| UC pro called off the app | 1 | | |

- **Models:** 8 answers came from Gemini `gemini-3.5-flash-lite`. The free daily quota ran out, so 19 came from the Groq backup `gpt-oss-120b`. The page says so.
- **Correction found by the replay:** "AC filter is dirty" was matched to a full AC service, so the agent named a UC service for a job P4 had done himself. The job guide had no "clean the AC filter" job, so one was added (DIY, with the UC service as the fallback), and that job was re-run.
- **Checked:** the 40-problem eval was re-run as v3 on the new guide (34 jobs) on 29 Nov, with no regressions (table above).

**Caveat:** v2 was fixed after seeing v1's misses on the same set, so its score is optimistic. The 3 user tests are the unseen test.

**User tests:** 3 people from the segment, using Ghar Next on their own homes, 29 Nov – 1 Dec (kit: `for_guide/user_test_kit_ghar_next.docx`). *Results to be added.*

## 9. Decision log (dated)
- **26 Nov:**
  - Read the brief and wrote the rules checklist.
  - Noted that the monthly cohort includes **existing customers, not just first-timers** ("first completed booking *in that month*"). So the rate is a mix, and the headroom is first-timers and occasional users.
- **26 Nov:**
  - Drafted the metric tree: Need comes up → UC comes to mind → UC wins over alternatives → booking completes.
  - Drafted 9 hypotheses (H1–H9), none of them "bad experience" or "needs an offer".
- **26 Nov:**
  - Checked each candidate source's `robots.txt` before collecting; skipped Trustpilot, Quora and Reddit-without-API.
  - Sampled Play reviews **evenly by star** so complaints and praise are both covered, keeping the real rating mix for reweighting (the brief's first bias).
- **26 Nov:**
  - Added two lenses for the brief's second bias (people who never come back leave no trace): YouTube comments on home-service videos that aren't about UC, and other apps' reviews mentioning UC.
- **26 Nov:**
  - The cleaning script's name-masking rule was too broad ("I am very happy" became "I am [NAME]" in 1,184 items, destroying content).
  - Narrowed it to names after "my name is" / "myself"; 3 items are masked now.
- **26 Nov:**
  - Golden set of 24 picked by keyword rules (no AI).
  - The labeller asked to label later, so the AI tagging started first. To keep the test fair, **the 24 golden items were held out of the run**. The AI tags them only after the hand labels are saved, with the same prompt version. So no AI answer for them existed while labelling.
- **26 Nov:**
  - Full tagging run: Gemini `gemini-3.5-flash-lite` (Groq `gpt-oss-120b` as backup), batches of 25, 3 parallel workers.
  - About 11,350 customer items; UC filings are kept apart as the company's voice.
- **26 Nov:**
  - Hit Gemini's free-tier limit (**500 requests per day per model**) after about 8,750 items.
  - The Groq backup refused large batches (per-minute token limit).
  - The untagged remainder is mostly 5★ Play reviews and YouTube comments, so analysing now would skew the bias lens.
  - **Paused** and resumed after the daily reset, keeping one model for the whole dataset instead of mixing in a second one for about 2,600 items.
  - The 359 items the Groq backup had already tagged were set aside (kept in `data/logs/groq_tagged_backup.jsonl`) to be re-tagged on Gemini. The backup is now switched off for tagging (`LLM_NO_BACKUP=1`), so a quota error stops the run instead of quietly changing model.
- **27 Nov:**
  - **InstaHelp kept out of the findings.** 815 relevant items are about InstaHelp, and the metric counts only core-category bookings, so those items are left out of every number and the ranking. They stay searchable in "Ask the data".
  - **Coverage check on 7,473 core items:** public posts state the category 92% of the time, but the city only 3.6%, the household 1.4% and how they found UC 1.2%. So the brief's city, household and channel comparison can't rest on public data alone.
  - Response: segments are compared only where a group has **30 or more items**, and smaller groups are listed with their n rather than charted. Each segment table also shows its share of 1–2★ reviews, so a complaint-heavy group isn't mistaken for a real difference. The interview screener (which asks city, household, how they found UC and whether they came back within ~3 months) is used as a mini-survey to fill the gap, kept separate from public data.
  - **Hosting:** the engine goes on Streamlit Community Cloud, separate from the Groww app on Render (both can't fit in Render's free 750 hours a month). Community Cloud sleeps an app after 12 hours without visits, so a GitHub Actions job opens it in a headless browser every 4 hours. The hosted app installs only what the dashboard needs, and a fresh install was tested end to end before deploying.
  - The overnight wait-then-tag run stopped when the laptop slept (nothing was tagged or lost). It was restarted and now asks Windows not to idle-sleep while it waits.
  - **Tagging finished** at 20:06 after the daily reset: all 11,351 customer items on one model (Gemini `gemini-3.5-flash-lite`, prompt `extract_v1`); 99.1% of quotes are found word for word. Background waits don't survive between turns in this app, so the run was done in foreground rounds.
  - Spot check found guessed return and trigger tags; corrected with an evidence-required second pass (§5 #2). The returners vs leavers comparison is now built only on what people actually said.
- **28 Nov:**
  - **Discovery Engine online** on Streamlit Community Cloud (Python 3.13). The code sits in a private GitHub repo; the app itself is public.
  - Before the first push, all 51 files were scanned for API keys, names, emails and phone numbers (none found), and the app was run from a clean copy with no API keys (all 4 tabs, every split, no errors).
  - The host's plain link shows a badge with the owner's GitHub profile. The `?embed=true` link hides it, so that is the link used in the deck and in this log (keeps the Fellow's name off the submission).
  - Live check: "Ask the data" answered a test question from 28 matching comments with every citation and all 3 quotes verified (2 Gemini calls).
  - **Golden set, survey and interviews handed to a second person** (the Fellow's guide), with a written pack (`for_guide/`). Labelling stays by hand with no AI tools.
  - The labeller's copy of the golden set drops the `pick_reason` column (e.g. "probably off-topic"), so the labels aren't steered by why an item was picked. The AI still has no answers for the 24 items.
  - The interview guide gained four follow-ups (F1–F4) for the five opportunities the brief allows, each marked unprompted or prompted in the notes.
  - **Problem locked (decision gate 2):** customers don't think of UC for their next, different home job. "Remember when it's due" is a secondary feature.
  - **Why not reminders as the main problem:** for long-cycle anchors (AC, cleaning, pest control), the next due date usually falls after 90 days.
  - **Why not the preferred pro:** a fix needs pro availability, which is pro management (banned), and the MVP can't book or message pros.
  - **Why not small jobs or off-app hiring:** their main levers are banned (pricing, pro rules).
  - Options and scoring: `step8_problem_options.md`; locked statement: `step8_problem_definition.md`.
  - **MVP redesigned (Ghar Fix → Ghar Next).** The first version only answered when the customer came with a problem, but the problem is that they don't come. Ghar Next moves the entry point to right after the first booking, builds the customer's own 90-day plan, and keeps the tested agent for "something broke?".
- **29 Nov:**
  - **Eval v3** on the 34-job guide: no regressions (§8).
  - **Success metrics and risks written** (`step10_metrics_risks.md`):
    - Business metric: R90. Product outcome: **cross-category** R90.
    - Leading indicators from the home check to booking.
    - Guardrails: nudge rate 0, DIY-first rate, due-date honesty, refunds and redos and turn-offs vs control.
    - A **rule-override rate** as a label-free early warning for the agent.
  - **A/B test sized from public numbers:** about 0.76M first-time users a quarter means a 10% arm for one month can detect a 2-point lift.
  - **12 risks**, each with a fix.
  - **Deck draft:** 10 slides (`deck/NL_UrbanCompany.pdf`), built from `deck/slides.html` by `deck/build.py`. The build checks every slide automatically: no text under 19 px (14 pt), nothing off the slide or into the "so what" bar, no overflow. The checker was tested by planting errors.
