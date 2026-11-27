# Step 2: Breaking down the 90-day rebook rate (first draft)

This is a **hypothesis tree built before any discovery**. It tells the Discovery Engine (step 3) what to look for. After the engine and the interviews (steps 3–4) we will revise it using evidence, and the brief asks us to show that change.

---

## 0. Reading the metric precisely

**90-day rebook rate (R90)** for month *m* = customers who complete another qualifying booking within 90 days of their anchor booking ÷ all anchored customers in month *m*.

- **Anchor booking:** a customer's *first completed booking in that month*, in a core category. InstaHelp is excluded.
- **Counts as a return:** any later completed booking, in any category, within 90 days.
- **Doesn't count:** redos, warranty claims, bookings that end in a refund.

**Three things this wording implies:**
1. **The cohort is everyone who used UC that month, not just new customers.** It says "first completed booking *in that month*", not "first booking ever", so a 5-year regular and a first-timer each count once. R90 is therefore a **mix**:
   `R90 = share_new × R_new + share_occasional × R_occasional + share_regular × R_regular`
   Regulars push the number up. The headroom is in **first-timers and occasional users**, which matches UC's own words: their biggest lever is "converting more new users into high frequency subscribers" (Q1 FY27 letter).
2. **90 days is shorter than many categories' natural cycle.** A salon or grooming customer naturally comes back within 90 days. An AC service, deep clean or painting customer usually won't need the *same* service for 4–12 months. For those anchors, the only route to a return is **a different category**.
3. **A return that ends in a refund or redo doesn't count**, so a return has to be a *successful* job.

**Assumption to confirm:** InstaHelp is excluded as an anchor. A later InstaHelp booking is technically "any category", but we **won't build a solution that depends on InstaHelp returns**, so our results don't hinge on how that's read.

---

## 1. The tree

```
R90: share of anchored customers who complete another booking within 90 days
│
├── WHO is in the cohort (mix; we don't steer it, but we report results per group)
│     ├── First-timers: the anchor is their first ever UC booking
│     ├── Occasional: a few bookings in the past year
│     └── Regulars: high-frequency, often subscribers
│
└── For each customer, a return needs all four of these:
      │
      ├── N. A NEED comes up within 90 days
      │     ├── N1 Same-category repeat is due (salon 3–6 wks; pest control follow-up; AC before summer)
      │     ├── N2 A different home need comes up (repairs, cleaning, appliance, beauty)
      │     └── N3 A life or calendar event (moving in, festival, guests, monsoon, summer)
      │
      ├── C. UC COMES TO MIND at that moment
      │     ├── C1 Knows UC does this category ("I thought UC was just for salon")
      │     ├── C2 Notices the need before it becomes urgent (planned, not breakdown)
      │     └── C3 Remembers the app and thinks of it first
      │
      ├── W. UC WINS over the alternatives
      │     ├── vs the same professional, called directly off the app
      │     ├── vs a known local person (building handyman, society vendor, the "AC guy")
      │     ├── vs a neighbour, family or WhatsApp-group referral
      │     ├── vs house help, landlord, DIY, or putting it off
      │     └── driven by: trust in who will come, effort and speed, "too small a job for an app",
      │         knowing roughly what it will cost, confidence it'll be done right
      │
      └── F. The booking COMPLETES and qualifies
            ├── F1 A slot is available at the time they want
            ├── F2 Not cancelled by either side
            └── F3 Done right first time (no redo or refund, which wouldn't count)
```

**Roughly:** `R_group ≈ N × C × W × F`, per need that comes up. More needs within 90 days means more chances to return.

---

## 2. What we can and can't influence, and how to measure each part

The brief asks which parts the product can influence **from the customer's side**, and how to measure them **using only what customers tell us or public data**.

| Part | Can we influence it from the customer's side? | How to measure it (customer-reported or public) | Expect it to vary by |
|---|---|---|---|
| **N1** same-category need due | **Partly.** We can't create needs (guardrail: no pushing unneeded services). We *can* help people notice a need that's really due | Survey: "When did you last get X done? When will it be due again?" Public: Google Trends seasonality per category | Category (short vs long cycle) |
| **N2** other home needs come up | **No**, the household decides. We can only be there when they arise | Survey or interview "need diary": every home job in the 90 days after their UC booking | Household type (owner/renter, family/single), home age |
| **N3** life events | **No** (but they're predictable moments) | Interviews; Reddit threads about moving in, monsoon, festivals | City, renters, new movers |
| **C1** knows UC does it | **Yes** | Survey: "Did you know UC does Y?" Reviews: "didn't know UC also…" | How they found UC; which category they started with |
| **C2** notices before it's urgent | **Yes**: reminders tied to *their own* cycle, not generic pushes | Interviews: planned vs reactive vs avoided (the brief asks this directly) | Category; planner vs reactive personality |
| **C3** thinks of UC first | **Yes** | Survey: "Who or what did you turn to first?" | Tenure, how often they use the app |
| **W** UC beats alternatives | **Yes, except price and pro pay** (banned). We can change trust, effort, cost clarity and continuity | Share of needs handled by UC vs others; reviews and Reddit on "called the same guy directly", "local guy is faster" | **City** (Tier 2 has strong local networks; UC says reliability is "the single biggest driver of conversion and repeat usage beyond the metros"), category, household |
| **F** completes and qualifies | **Only a little** (supply and pro management are banned). The customer side can make better job descriptions, flexible rescheduling and accurate expectations | Public complaints about cancellations or no slots; survey "tried to book but couldn't" | City, time of day, category |

**From UC's own public data** (shareholder letters, saved in `sources/public_filings/`):
- **83% of FY26 NTV came from retained customers, up from 72% in FY22.** Customers acquired in FY18 now spend nearly twice what they did in their first year. (Q1 FY27 letter. The brief says about 84%.)
- **The company names repeat as a lever:** "The biggest growth levers ahead are converting more new users into high frequency subscribers, expanding assortment into underpenetrated categories…" (Q1 FY27). And for Tier 2: "The next lever is repeat behaviour: expanding assortment beyond base service SKUs" (Q2 FY27).
- **Scale:** about 8.6 million annual transacting users, and about 0.76 million first-time users in Q2 FY27, up 28% YoY (Q2 FY27).
- **Time to return is tracked internally:** "Consumer habits such as booking frequency and time to return evolve gradually" (Q2 FY27).
- **In InstaHelp micro-markets, about 45% of new users now arrive through InstaHelp** (Q2 FY27). Those people's first *core* booking would be an anchor, so how they first found UC matters.

---

## 3. Where returns probably leak, as hypotheses for the engine

Each one is phrased so the engine can find evidence **for or against** it. None of them is "bad experience" or "needs an offer"; the brief bans both framings.

| # | Hypothesis | Tree part | What would support it |
|---|---|---|---|
| H1 | **"UC is my salon app."** People link UC with the one category they first used, so other needs go elsewhere | C1 | "Didn't know UC does plumbing"; first category ≠ later needs |
| H2 | **A good job leaks off the app.** After a good experience people keep the professional's number and call them directly next time | W | "I just call him directly now"; pro shares number |
| H3 | **Maintenance is invisible until it breaks.** AC, pest, water purifier and chimney needs aren't noticed until they fail; then speed wins and the nearest local option gets the job | C2, W | "AC stopped working, called the local guy because he came in an hour" |
| H4 | **"Too small for an app."** Small fixes (a tap, a switch, a hinge) go to the building handyman | W | "Not worth booking for one switch"; minimum-charge complaints |
| H5 | **The booker isn't the decider next time.** House help, landlord, spouse or parents handle the next need | N, C | Renters: "landlord sent his plumber"; family members booking for parents |
| H6 | **Planners return, reactors don't.** People who plan home care (salon regulars, festival cleaners) come back; people who only react to breakdowns don't think of UC | C2 | Mentions of schedules and routines vs crisis language |
| H7 | **Every booking feels like a new gamble.** A new professional each time means re-taking a risk, so a known local person feels safer | W | "Never know who'll come"; asking for the same pro |
| H8 | **Nothing happens after the job.** There's no sense of what's next, when it's due again, or what the warranty covers, so the relationship ends at payment | C2 | "After the service, nothing" |
| H9 | **How people arrived shapes whether they stay.** Coupon-led, urgent-need or InstaHelp-led first-timers return less than word-of-mouth ones | Mix, C | Acquisition-channel mentions in reviews and Reddit |

---

## 4. What this means for step 3 (the Discovery Engine)

- **Fields the engine tags on every post:**
  - service category;
  - need trigger (planned / reactive / seasonal / life event);
  - **alternative used** (same pro directly, local person, referral, house help, DIY, postponed);
  - reason they did or didn't return, *including non-negative reasons*;
  - household type;
  - city tier;
  - how they found UC;
  - return signal (returned / didn't / unknown).
- **Handling the two biases the brief names:**
  1. **Negativity bias:** don't treat complaint volume as importance. Compare with 4–5★ reviews and neutral posts, and score opportunities by *how often a reason appears among people who were otherwise happy*.
  2. **Silent non-returners leave no trace:** also collect **home-service conversations that don't mention UC at all**, such as Reddit threads like "how do you find a reliable plumber in Pune". These show what people do instead, which is exactly the behaviour of customers who never came back.
- **Opportunity score per hypothesis:** how often it appears × how many of the 90 days it affects (by category cycle) × how much it's within our control (from the table in §2). This is a first proxy that we'll refine in step 3.

---

## Sources
- [Q1 FY27 shareholder letter](https://www.medianama.com/wp-content/uploads/2026/08/Urban_Company_Shareholders_Letter_and_Results_Q1_FY27.pdf)
- [Q2 FY27 shareholder letter](https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/Urban_Company_Shareholders'_Letter_and_Results_Q2_FY27.pdf)
- [Q4 FY26 shareholder letter](https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/Urban_Company_Shareholders'_Letter_and_Results_Q4_FY26.pdf)
- [Q2 FY27 earnings call transcript](https://nsearchives.nseindia.com/corporate/URBANCO_17102026193006_Urban_Company_Transcript_16102026.pdf)

Local copies are in `sources/public_filings/`.
