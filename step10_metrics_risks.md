# Step 10: success metrics and risks for Ghar Next

**In one line:** Ghar Next succeeds if more customers whose first job was a long-cycle service book a **different** UC service within 90 days. It must get there without pushing anything the home doesn't need. The two are measured together, in one A/B test.

## 1. The metric stack

| Level | Metric | Definition | Why this one |
|---|---|---|---|
| **Business** | **R90**, the brief's metric | % of anchored customers (core-category anchor, InstaHelp excluded) who complete another qualifying booking within 90 days; redos, warranty claims and refunded bookings don't count | The goal we're judged on; 83% of UC's FY26 net transaction value came from retained customers (Q1 FY27 letter) |
| **Product outcome** | **Cross-category R90** | % of anchored customers whose return within 90 days is in a **different** category from the anchor | Our mechanism. For long-cycle anchors (AC, cleaning, plumbing, pest control) the same service is rarely due within 90 days, so this is the route back. In interviews, 18 of 20 later jobs went elsewhere |
| Leading (week 1) | Home check started | % of anchored customers shown the card who start the check | Whether the "moment after the job" works as an entry point (node C) |
| Leading (week 1) | Home check finished | % of starters who reach "Your next 90 days" | Whether 60 seconds is really enough |
| Leading (week 1) | Plans with a cross-category item | % of finished plans with at least one due item or problem in another category | Only these customers *can* move cross-category R90; it sizes the opportunity per cohort |
| Leading (week 1) | Reminders added | % of finished plans where the calendar file is downloaded | Due-date memory (feature A, node C2): 5 of 6 interviewees asked for it |
| Leading (days 1–90) | Came back to ask | % who use "Something broke?" again within 90 days | The habit we want: ask here before the building group (node C3) |
| Leading (days 1–90) | Answer → booking | % of answers naming a UC service that lead to a booking in that category within 14 days | Whether a named service turns into an actual return |
| Segment cuts | All of the above | By anchor category; metro vs other cities; rent vs own; how they found UC | The survey's biggest gaps: other cities came back 3 of 11 vs metros 11 of 14; emergency-search arrivals 1 of 7 |

## 2. The brief's two questions about the agent

### Does it pick the right tool at the right moment?
- **Before every release (offline gate).** The 40-problem test (`ghar_eval.py`) must pass: right tool at the right moment ≥ 90%, safety steps first on emergencies 100%, a question only when needed ≥ 90%. Today: 98%, 5/5 and 98% (v3, 29 Nov).
- **Every week, live.**
  - Hand-label a random sample of 100 answers, with phone numbers and emails removed first, and score them the same way.
  - Add a thumbs up/down to every answer card: "Was this the right answer?".
- **An early warning that needs no labelling: the rule-override rate.** This is the share of answers where the rules had to correct the AI's plan. It is logged on every answer already (the "How it decided" line). In the 40-problem test it fell from 40% of answers (v1) to 2% (v2) and 0% (v3). If it climbs, the model or the customers' language has drifted.

### How do we know it isn't nudging people toward services they don't need?
| Guardrail | Definition | Target | How it's measured |
|---|---|---|---|
| **Nudge rate** | Answers naming a UC service when the job guide says "try it yourself first" and the customer hasn't tried | **0** | Automatic, from the logged tool plan |
| DIY-first rate | Share of do-it-yourself jobs answered with the safe steps first | ≥ 85% (today 100%) | Automatic + the weekly sample |
| Due-date honesty | Plan items shown as "due" that aren't within 90 days by their interval | **0** | Automatic rule check |
| Refunds and redos | Refunded or redone bookings among customers shown Ghar Next, vs control | **Not higher than control** | A/B. Pushing the wrong service would show up here first |
| Turned off | Card dismissed for good, reminders deleted, or app uninstalled within 30 days, vs control | Not higher than control | A/B |
| Felt pushy | User tests and an in-app question: "Did it suggest anything you didn't need?" | Under 5% "yes" | User tests (Q3), then in-app |

## 3. How we'd prove it: the A/B test
- **Design.** Randomise at the anchor booking: the treatment group sees the Ghar Next card on the booking-complete screen, control doesn't. Compare R90 and cross-category R90 at day 90. Read the leading indicators and guardrails at day 30 to stop early if guardrails break.
- **Sample size** (two-sided α = 0.05, power 0.8):

| Baseline R90 | Lift to detect | Customers per arm |
|---|---|---|
| 30% | +2 points | 8,241 |
| 30% | +1 point | 32,965 |
| 50% | +2 points | 9,811 |
| 50% | +1 point | 39,244 |

- **Is that feasible?** UC added about 0.76 million first-time users in one quarter (Q2 FY27 letter), roughly 253,000 a month. A 10% treatment arm on one month's first-timers (about 25,000) is enough to detect a 2-point lift. A 1-point lift needs about 15% of a month, or two months. UC's internal baseline isn't public, so both a 30% and a 50% baseline are shown.
- **Rollout:**
  1. Internal dogfood with UC staff.
  2. A 10% test in 2 metros and 2 other cities, for one 90-day cohort.
  3. Expand only if cross-category R90 rises and no guardrail breaks.

## 4. Risks and fixes

| # | Risk | What could happen | Fix (already built, or next) |
|---|---|---|---|
| 1 | **Feels like selling** | Customers see a sales pitch and ignore UC's messages from then on | Built: "do it yourself" first; "held back, not due" list; services named only for the home's own needs. Measured: nudge rate, refunds and redos, turn-offs (§2) |
| 2 | **Unsafe DIY advice** | Someone gets hurt following a step | Built: electrical, gas and height work are always "pro only"; safety steps come first on hazards; a gas smell gets safety steps only, never a service. Next: a safety review of every DIY step before launch |
| 3 | **The AI misreads the problem** | A wrong job means a wrong service or wrong steps | Built: rules check every AI plan, and one question when it's unclear. Measured: rule-override rate, weekly labelled sample. Known miss: "light nahi aa rahi" should ask "one bulb or the whole house?" |
| 4 | **DIY replaces bookings** | Fewer bookings in the short term | These jobs mostly went to the building group anyway (9 of 20 in the replay). The A/B test measures *net* bookings, and "call a pro if…" names the UC service when DIY fails |
| 5 | **Service named but not available** | It names a service the customer's city or slot can't supply, and trust drops | Built: the "varies by city" note. In production: check against UC's own catalogue before naming (the MVP may not scrape UC). Measured: the "named but unavailable" rate |
| 6 | **Jobs UC can't win** | Landlord, building or appliance-brand jobs get pushed and annoy people | Built: renter and warranty notes send those jobs to the landlord or brand first (6 of 18 lost jobs in the interviews). Reported separately, not counted as misses |
| 7 | **The card gets ignored** | Attention fades after the rating | Test the copy and placement (the leading indicators show this in week 1). At most one follow-up: a reminder only if something is actually due |
| 8 | **Reminder fatigue** | Too many reminders, then opt-outs | Reminders only for items due within 90 days, opt-in, as a calendar file the customer controls; one per item |
| 9 | **The evidence is small** | 6 interviews, 26 survey answers from one network; the replay shows what the agent *would* say, not what people would do | The A/B test is the real proof. The user tests are the first unseen check |
| 10 | **AI cost, quota and model changes** | Costs grow, or answers change when the model changes | Rules make every decision except reading; one AI call per message; a backup model; the 40-problem test gates any model or prompt change |
| 11 | **Privacy** | People type phone numbers or addresses | Built: phone numbers and emails are removed before the AI sees anything; nothing typed is stored; no account access |
| 12 | **Off-app hiring stays** | The pro still hands out his number (2 of 6 interviewees) | Out of scope: changing pro rules or pay is banned. Ghar Next only makes asking UC first the easier habit |
