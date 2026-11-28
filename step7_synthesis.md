# Step 7: what the interviews and survey say about the engine's findings

**Bottom line:** UC is not the first thing people think of for their next home job. That was the clearest split in the survey: 14 of 14 people who open UC first came back within about 3 months, against 1 of 11 who first call someone they know or ask a group. The interviews show two customer-side reasons behind it:
- **Nobody reminds them when a service is due.** 5 of 6 expected or wanted a reminder or follow-up. The engine found this in only 6 public posts.
- **They don't know what else UC does.** All 6 were unaware of at least one service UC offers. 3 had a real job in such a service that went to someone else or stalled.

**Sources and limits**
- **Interviews:** 6, run by the Fellow's guide using `step7_interview_guide.md`, with people picked from the sign-ups. 2 came back within about 3 months and 4 didn't (one of the 4, P3, had come back after earlier bookings).
  - The notes were typed up by the interviewer and received on 28 Nov. *Call dates: to be added.*
  - The follow-up questions F1–F4 were added to the guide on 28 Nov. Their U (unprompted) / P (prompted) marks are treated as indicative, and the findings below lean on the timeline answers (Q3–Q6) first.
- **Survey:** the sign-up form, 28 responses typed into a sheet by the guide (no form timestamps). 26 booked in the last 6 months and are analysed: 15 came back within ~3 months, 11 didn't. `step7_survey.py` → `data/survey_summary.csv`.
- **Bias:** a small, self-selected sample from the guide's network, so it shows direction, not size. Survey splits are associations. People who come back may open UC first *because* they come back, not the other way round.
- Raw answers stay out of the repo (`interview_answers/`, `survey_answers/`).

## 1. Verdict on each opportunity the brief allows

| Opportunity (engine theme) | Engine: items · node | Interviews | Survey | Verdict |
|---|---|---|---|---|
| **No reminder when a service is due** | 6 · C | 5 of 6 expected a reminder or follow-up when the job ended (Q3: P1–P5). P1, P2 and P4 named it as what would bring them back (Q6). P5 keeps her own phone reminder: "UC doesn't remind me." P1 forgot a planned sofa clean: "Yaad hi nahi rehta." | Not asked | **Confirmed, and far bigger than public data shows.** Public reviewers rarely write about what didn't happen. Applies to recurring services (AC, pest control, cleaning, salon); P4: plumbing has no cycle. |
| **Can't find a service UC offers** | 69 · C | All 6 didn't know at least one service UC offers (F2, asked). 3 had a real job in one that went elsewhere or stalled: P1's cockroaches went to a local flyer ("Pest control bhi karte hain? Pata hi nahi tha"); P5's balcony seepage was stuck for months ("I had no idea"); P4 doesn't know who to call for a damp wall (Q5, unprompted). | One-service customers came back 3 of 10 (30%); two-or-more 12 of 16 (75%) | **Confirmed, and bigger than public data shows.** P5: "I only use UC for things I already know UC does." |
| **Can't rebook my preferred professional** | 83 · W | Returners already ask for the same pro (P2, P5, unprompted) and will wait for them. Non-returner P6 wanted her cleaner back but "pata nahi same wali kaise book karte". P1 and P3 want "wohi banda" again (Q6). | Not asked | **Confirmed, with a twist.** The request feature exists, but non-returners don't know it's there, and a favourite pro is often busy (P5). |
| **Hiring the same pro off the app** | 36 · W | 2 of 6, both unprompted: the pro offered his number himself, citing the app's commission (P1) or a lower price (P3). P3 now calls that electrician directly. P2 finds asking for a number awkward. | Not asked | **Confirmed, and pro-initiated.** Fixes on the pro side (pay, rules) are banned. The customer-side angle is making the app the easiest way to get the same person back. |
| **Small jobs don't seem worth booking** | 96 · W | 5 of 6 unprompted. Taps, switches and bulbs go to society staff, the landlord's person, a husband or DIY. Reasons: the minimum charge (P1, P3, P6), app slots (P4, P6), and the local person comes in 10–15 minutes (P1, P3). P2 would try "agar fixed price ho". | Not asked | **Confirmed, but hard to move.** The main levers are the minimum charge (pricing, banned) and speed. |

## 2. What the survey adds (26 people who booked in the last 6 months)

| Split | Came back within ~3 months |
|---|---|
| Opens UC first, or "depends on the service" | 14 of 14 |
| First calls someone they know, or asks family, neighbours or a group | 1 of 11 |
| First heard of UC from a friend or family | 7 of 8 |
| First found UC by searching online when something broke | 1 of 7 |
| Booked 2 or more types of service | 12 of 16 |
| Booked only 1 type of service | 3 of 10 |
| Lives in a metro | 11 of 14 |
| Lives in another city | 3 of 11 |
| Rents | 10 of 12 |
| Owns | 5 of 12 |

**Read with care:**
- **Emergency first-timers rarely return.** People who found UC in an emergency mostly used it once (1 of 7 came back), which fits P1 and P4.
- **Renters vs owners.** Renters came back more than owners. This cuts against "someone else decides" (landlords), which came up for renters P2 and P4. With 12 in each group, it may be noise.

## 3. What the engine didn't have (new from interviews)

- **The landlord or building decides.** Repairs in a rented flat go to the landlord's person (P2, P4). In owned flats they go to the building association's plumber (P5). There's no customer-side fix.
- **Appliance repairs go to the brand.** A geyser and two washing machines went to the brand's service centre (P1, P2, P3; P1 and P2 said it was under warranty). This is a structural loss, not a fixable one.
- **A coupon brought one person back.** It worked for P2 three days after her visit. Discounts are banned. Whether a plain reminder at the same moment would do the same job is a question for the MVP test.
- **Surprise charges or upselling at the door came up in 4 of 6** (P1, P3 and P4 on price; P6 on pressure to add jobs), and for P4 it is the reason he won't return ("App pe jo rate dikha, door pe wo nahi tha"). This matches the engine's failure themes. The brief rules out "bad experience" as the problem framing, so it stays as context.

## 4. What this means for step 8 (problem definition)

The two strongest customer-side candidates are both node C ("UC doesn't come to mind for the next need"), controllability 3:

1. **Due-date memory.** After a recurring service, nothing tells the customer when it's due again, so the next job goes to whoever is closest.
2. **Discovery at the moment of need.** Customers don't know UC covers the job in front of them, so they ask the building or a group instead.

Rebooking the preferred pro is the third option (node W, controllability 3). Small jobs and off-app hiring are real but mostly need levers the brief bans.
