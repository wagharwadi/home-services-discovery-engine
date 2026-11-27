# Step 1: Rules checklist, Urban Company graduation project

Source: `southindiantopfellowdusribar.pdf` (the NextLeap problem statement, 10 pages) and the submission page screenshot.
We check every item here before submitting.

**Deadline: Sat 13 Dec 2026, 3:59 PM IST.** Late submissions are not accepted, even by seconds. Our own target is 12 noon.

## The brief
- **Role:** PM on Urban Company's Consumer Growth team.
- **Goal metric:** % of customers who complete another booking within 90 days of a completed booking.
  - **Cohort:** pick a month. Each customer whose *first* completed booking that month was in a core category is counted once; that booking is their *anchor booking*.
  - **Excluded:** InstaHelp (quick-service housekeeping).
  - **Counts as a return:** any later completed booking, in any category, within 90 days of the anchor.
  - **Doesn't count:** redos, warranty claims, bookings that end in a refund.
  - **Why it matters:** about 84% of Urban Company's net transaction value comes from repeat customers (linked source in the brief).
- **We are not given the user problem.** Finding it is the task.
- **Hard limits on the solution:**
  - no discounts, coupons or memberships;
  - no pricing changes;
  - no changes to what professionals earn or how they're managed;
  - it must work from the **customer's side**.
- **Problem framing that is banned:** "they had a bad experience" or "they need an offer". We must explain why people didn't come back **even when nothing went wrong**.

## Part by part
| Part | What's required | Watch out for |
|---|---|---|
| 1. AI Discovery Engine | Analyse feedback at scale: App/Play Store, Trustpilot and complaint forums, Reddit (Indian city and household communities), social media, YouTube comments, UC shareholder letters and earnings calls, other public conversations | **Only permitted sources; never logged-in UC pages or the app.** Must show how it handles 2 biases: public posts over-represent bad experiences, and people who silently never return leave no trace. Must go beyond summaries and sentiment: **find, quantify and compare opportunity areas**. Split by category, city, household type and how they first found UC |
| 2. Metric breakdown | Our own decomposition of the 90-day rebook rate into product outcomes and behaviours | Which parts the product can influence from the customer's side; how to measure each with only customer-reported or public data; differences by category, city, household |
| 3. User research | **5–6 interviews** in the chosen segment, all with a UC booking in the last 6 months | Mix of **people who did and didn't rebook within 90 days**; **more than one category**; **record each person's total bookings**. **Collect no screenshots, invoices, addresses, phone numbers or personal documents** |
| 4. Problem definition | Segment, journey scenario, product outcome, root cause, **existing workarounds**, user value, business case | Show the thinking evolving: Metric → Outcomes → AI discovery → Interviews → Problem; show where interviews **confirmed or challenged** the engine |
| 5. AI-native MVP | Deployed to production; a mentor must be able to do a **real task** with it | **It must not book services, message UC or professionals, act on an account, or scrape UC.** It works only from what the customer gives it plus public information |
| 6. User tests | **At least 3 users** from the segment use the MVP on a real task | Document what we learned and what we'd change next |
| 7. Success metrics | Business metric → leading indicators → guardrails, each defined with a rationale | **New this time:** how we'd measure whether the **agent picks the right tool at the right moment**, and how we'd know it **isn't nudging people toward services they don't need** |
| 8. Risks | Main risks for our specific solution, with mitigations | |

## Deliverables (submission form)
1. **AI Discovery Engine link**, where the workflow can be tested, plus **one slide** in the deck explaining how it works.
2. **10-slide PDF deck** covering:
   - metric decomposition;
   - discovery findings;
   - user research;
   - target segment;
   - root cause and problem;
   - why this solution;
   - MVP and user tests;
   - success metrics;
   - risks and limitations.
3. **Deployed AI-native MVP link** that anyone can use.
4. **AI Evidence Log**: one document, view access for anyone with the link. It must include:
   - sources and the volume analysed;
   - a **golden set of ~20 items labelled by hand**, how often the engine agreed, and **where it failed**;
   - **2–3 places where we rejected or corrected AI output**, and why.

## Deck rules (same as last time)
- **No Fellow name** anywhere in the deck.
- **10 slides at most**, including any title slide.
- **Titles state the message**, not "Problem".
- Readable text on any background.
- **Colour-blind-safe** colours.
- **Supporting material linked**, with access open to anyone; locked links lose marks.
- **Under 40 MB.**
- **File name: `NL_UrbanCompany.pdf`.**
- **Minimum font 14 pt** (our HTML deck: 19 px or more on a 1280×720 page, as last time).

## What's different from the Groww project
- **The product is fixed** (Urban Company), so Gate 1 is about the metric breakdown, not picking a company.
- **The metric breakdown is its own part and its own deck item.**
- **The engine must handle bias and score opportunities**, not just find themes.
- **Golden-set labels are made by hand.** Last time AI drafted them and you reviewed; this time you label first and we compare after.
- **Interview rules are stricter:**
  - people who did and didn't rebook;
  - 2 or more categories;
  - total booking count for each person;
  - no personal documents.
- **The MVP is clearly an agent with tools**, and the metrics must show it picks the right tool, plus a guardrail against unneeded upsell.
- **Mentors will test the MVP on a real task,** so it has to work for real.
- **Time:** about 17 days, against about 4 last time.
