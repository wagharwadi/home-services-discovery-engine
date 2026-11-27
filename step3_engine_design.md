# Step 3: Discovery Engine design and source plan

The order is the same as last time:
1. **Collect** (this step).
2. **You hand-label the golden set** *before* the AI runs (step 4).
3. **AI analysis**: tagging, themes, opportunity scores (step 5).
4. **Deploy** the engine link (step 6).

---

## 1. What the engine must answer (from the brief)
| Brief question | How the engine answers it |
|---|---|
| What do customers expect once a booking is complete? | `stage = after_completion` items: expectations, follow-up, warranty |
| How do they decide a home service is needed, and when? | `need_trigger`: planned / seasonal / reactive breakdown / life event |
| Who or what do they turn to next time (same or different service)? | `alternative_mentioned`: same pro directly, local provider, referral, WhatsApp/society group, house help, landlord, DIY, other app, put off |
| Why did or didn't they book again, in their own words? | `return_signal` + `reason_codes` + a verbatim quote |
| What do they do outside the app? | `alternative_mentioned`, plus conversations that **don't mention UC** |
| What separates people who return from people who don't? | Compare reason codes for `returned / regular` vs `didn't / switched` |
| Differences by category, city, household, how they found UC | `category`, `city_tier`, `household`, `acquisition` fields → split charts |
| Consistent unmet needs | Themes (AI-proposed, human-reviewed) → ranked opportunities |

---

## 2. Sources: allowed, planned volume, and the bias each brings
Rule from the brief: **only sources we're permitted to access, and never logged-in UC pages or the app.** We checked each site's `robots.txt` (its rules for automated tools) on 26 Nov.

| # | Source | Allowed? | Planned volume | What it adds | Bias |
|---|---|---|---|---|---|
| 1 | **Play Store**, UC app | Yes, public reviews (same method as last project) | ~15,000: up to 3,000 per star rating, plus the newest | Largest volume; all categories | App rating is 4.76★, so *positive*-heavy. We collect evenly by star, then reweight (§4) |
| 2 | **App Store**, UC app (id 1032480595) | Yes, Apple's public review feed | ~500 (the feed's limit) | iOS users, mostly metro | Similar to Play |
| 3 | **consumercomplaints.in**, UC company page | Yes, `robots.txt` allows it | ~1,500 complaints (all of them) | Long, detailed stories: what happened after the job | **Strongly negative**; reported separately |
| 4 | **Voxya** complaints | Yes | ~80 | Same | Negative |
| 5 | **YouTube comments: UC videos** (customer-side: cleaning, salon, AC, InstaHelp reviews) | Yes, official YouTube API (your key works) | ~20 videos, ~3,000 comments | Hinglish, real reactions | Mixed; we drop UC *partner/job* videos |
| 6 | **YouTube comments: home-service videos that aren't about UC** (AC service tips, deep-clean cost, finding a maid or plumber) | Yes | ~15 videos, ~2,000 comments | **What people do instead of UC** (the silent-non-returner lens) | Neutral |
| 7 | **Other apps' Play reviews that mention UC** (Snabbit, Yes Madam, Pronto, NoBroker services) | Yes | Only reviews mentioning "urban", ~300–800 | People who **switched away** and why | Switchers |
| 8 | **UC shareholder letters and earnings calls** | Yes, public filings (4 saved) | 4–6 documents | The company's own view: retention, frequency, Tier 2, categories | Company spin |
| 9 | **National Consumer Helpline dashboard** (government) | Yes, public | Grievance counts by type | An official complaint mix to compare with ours | Complaints only |
| 10 | **Reddit**: Indian city and household subreddits | **Only through Reddit's official API.** Reddit blocks access without a login, and its `robots.txt` forbids scraping | ~500–1,500 posts and comments if we get access | Best source for "how do you find a reliable plumber"-type conversations | Metro, young, renters |

**Skipped, with reasons (goes in the Evidence Log):**
- **Trustpilot:** `robots.txt` forbids it.
- **Quora:** `robots.txt` forbids it.
- **X / Instagram:** no free API.
- **UC's own website reviews:** curated by UC, and we're avoiding collecting from UC itself.
- **Reddit without the API:** blocked.

**Volume target:** about 20,000 raw items, then 2,500–4,000 relevant after cleaning and filtering.

---

## 3. Pipeline
```
collect → clean → relevance filter → golden set (you label by hand) → AI tagging (fixed fields)
       → themes (AI proposes, you review) → quantify + bias-correct → opportunity scores → dashboard
```
- **Clean:**
  - remove duplicates;
  - **strip personal data**: names, phone numbers, emails, addresses, order IDs;
  - drop items under 6 words;
  - drop UC *partner/job* content ("how to join UC as a beautician").
- **Relevance:** keyword rules first, then the AI confirms "about a customer's home-service experience or decision".
- **AI tagging:**
  - Gemini (Groq as backup, same as last time) on batches of 20;
  - strict JSON with these fields:
    - `category`
    - `stage` (before booking / during service / after completion / rebooking)
    - `return_signal` (returned, regular, will return, won't return, switched away, unknown)
    - `need_trigger`
    - `alternative_mentioned`
    - `reason_codes` (H1–H9 from step 2, plus experience issues)
    - `household`
    - `city_tier`
    - `acquisition`
    - `unmet_need`
    - a **verbatim quote**, checked word for word against the source text
- **Themes:** the AI proposes them from unmet needs. **You review, merge and fix them.** Every correction is logged, because the Evidence Log needs 2–3.

---

## 4. Handling the two biases the brief names
**1. Public posts over-represent bad experiences.**
- Collect Play reviews **evenly by star**, then **reweight** each star group to the app's real rating mix. Every theme share is shown both raw and reweighted.
- Main lens, **"otherwise happy"**: why don't 4–5★ customers who say the job went well come back? This directly answers the brief's "even when nothing went wrong".
- Complaint sites are shown **separately** and never mixed into the main shares.

**2. Customers who never came back leave no trace.**
- **Sources 6, 7 and 10 aren't about UC reviews.** They show what people do for home needs *instead*: call the same pro, the local guy, a neighbour, the society group.
- Wherever someone says they used UC once and then didn't, compare them with self-described regulars.
- **We say what the engine can't see.** The gap gets filled by step 4's interviews: people who didn't rebook, as the brief requires. The dashboard says so on screen.

---

## 5. Golden set (step 4, before the AI runs)
- About **24 items picked by keyword rules only (no AI)**, a mix of sources, categories and star ratings, plus hard cases (Hinglish, partner-side, off-topic).
- **You label them by hand** in a simple sheet. The brief says "labelled by hand", so this time the AI doesn't draft the labels.
- Then we run the engine and measure **agreement per field and where it failed**.

## 6. Opportunity score (step 5)
**Reach** (reweighted share) × **Leverage on the 90-day metric** (which part of the tree; short- vs long-cycle category) × **Controllability** (customer-side, within the bans) × **Confidence** (how many sources, golden-set agreement). The dashboard shows each part, not just the total.

## 7. Engine link (step 6)
- A Streamlit dashboard with:
  - themes and splits (category, city, household, how they found UC);
  - the **returned vs didn't** comparison;
  - ranked opportunities;
  - "ask the data", with real quotes;
  - live tagging of any pasted text.
- **Hosting decision for step 6:** the Groww app on Render is still kept awake around the clock (~720 of the 750 free hours a month). A second always-awake service won't fit, so we'll either pause the Groww app or host the engine elsewhere.
