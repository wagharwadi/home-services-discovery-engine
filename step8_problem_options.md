# Step 8: which problem to solve (decision gate 2)

**Decided 28 Nov: option B, with A as a secondary feature.** The locked statement is in `step8_problem_definition.md`.

**Recommendation: option B.** Customers don't think of UC for their *next, different* home job. For most anchors that is the only way back within 90 days, and it's the leak the interviews show most clearly.

## Why "a different job" matters for this metric
- **Long cycles.** The metric counts *any* completed booking within 90 days. For an AC, deep-clean, pest-control, painting or plumbing anchor, the same service isn't due again for 4–12 months. For these customers the route back within 90 days is a **different service** (step 2, §0).
- **What the interviews found.** In the weeks after their anchor booking, the 6 people had **20 other home jobs. UC got 2.** UC offers every one of the other 18 services.
- **Some losses aren't winnable.** 6 of the 18 were in the hands of a landlord, the building association or the appliance brand.
- **UC was barely considered for the rest.** It came to mind in only 5 of the 18 cases, and briefly ("ek second ke liye").

## The options

| | A. Remember when it's due | **B. Know UC can do the next job** | C. Get my preferred pro back |
|---|---|---|---|
| **Problem** | After a recurring service, nothing tells the customer when it's due again | When a different home job comes up, the customer doesn't know UC covers it, so they ask the building or a group | Customers who liked a pro don't know how to get them again, or the pro is busy |
| **Metric tree node** | C2 notices before it's urgent | C1 knows UC does it + C3 thinks of UC first | W continuity of the person |
| **Public data (engine)** | 6 items | 69 items | 83 items |
| **Interviews** | 5 of 6 expected a reminder | All 6 unaware of at least one service. 3 lost or stalled a real job in one (pest control, seepage, damp wall). 18 of 20 later jobs went elsewhere | 2 returners already request their pro; 1 non-returner didn't know how |
| **Survey (26)** | Not asked | One service booked: 3 of 10 came back. Two or more: 12 of 16 | Not asked |
| **Fit with the 90-day metric** | **Weak.** Most next due dates fall *after* 90 days (AC, cleaning, pest control). Helps salon, which already returns | **Strong.** A different service within 90 days is the main route back for long-cycle anchors | **Medium.** Mostly same-category returns |
| **Fixable from the customer side, within the brief** | Yes | Yes | Partly. Pro availability and supply are pro management, which is banned |
| **AI-native MVP a mentor can try on a real task** | A home-care calendar from what you tell it. Real, but thin | Describe any home problem → the agent works out what job it is, DIY or pro, whether UC covers it, what to ask and expect, and adds anything recurring to your calendar | Hard: it can't book, message pros or act on accounts, so it can only explain the request feature |
| **Risk of nudging unneeded services** | Medium (reminders can push) | Medium. Guardrail: the agent must say "you can do this yourself" when that's true, and this is measured | Low |

**Not taken forward:**
- **Small jobs (96 items).** The main levers are the minimum charge (pricing) and speed. Pricing is banned.
- **Hiring the same pro off the app (36).** It starts with the pro, and pro-side fixes are banned.

## Option B written out (draft problem definition)

| Part | Draft |
|---|---|
| **Segment** | Occasional customers whose anchor was a **long-cycle job** (AC, cleaning, plumbing, pest control, painting). They handle their next, different home job through the building or a local contact. Over-represented: people who found UC in an emergency (1 of 7 came back), people outside the metros (3 of 11), and people who have booked only one type of service (3 of 10). |
| **Journey scenario** | P6, Bhopal: books a kitchen deep clean on UC before Diwali, and the work is fine. Two weeks later a wall needs a touch-up. She asks the society group, and three people name the same painter. Then the AC needs a service, so she calls the local shop's "AC guy". Then the flush leaks: a plumber from the WhatsApp group. UC crossed her mind "ek second ke liye". In her words: "Group mein poochh lo, sab bata dete hain. UC mein kisko poochhun?" (Ask the group and everyone tells you. Who do I ask on UC?) Others didn't even know UC covered the job: P1's cockroaches went to a number on a lobby flyer ("Pest control bhi karte hain? Pata hi nahi tha"). |
| **Product outcome** | More anchored customers complete a **booking in a different service** within 90 days. |
| **Root cause** | Customers file UC under the one job they booked. When the next, different job comes up, often urgent or small, nothing links it to UC. The fastest route they know is the building or WhatsApp group. This happens even when the first job went fine. |
| **Existing workarounds** | The society WhatsApp group, the guard's or watchman's number, the pro's personal number, the brand's service centre, a spouse or DIY, or putting it off for months (P5's seepage, P6's terrace). |
| **User value** | Know what the job is and whether it needs a pro, get a trusted person without asking around, and know what to expect, instead of a stalled job. |
| **Business case** | 83% of UC's FY26 net transaction value came from retained customers (Q1 FY27 letter). UC names "expanding assortment into underpenetrated categories" and repeat behaviour "beyond base service SKUs" as its growth levers (Q1 and Q2 FY27). Option B moves exactly that: cross-category repeat. |
| **Where interviews changed the engine's view** | The engine ranked small jobs (96) and the preferred pro (83) first, and reminders last (6). Interviews moved "doesn't know UC does it" and the cross-category leak to the top. Public posts describe what went wrong, not the job someone never thought to book. |

**Open questions:**
- **Fold A into B?** The agent could add anything recurring it learns to the customer's calendar (A as a feature). That is cheap and was asked for by 5 of 6, but it shouldn't be the headline.
- **Call dates** for the interviews are still needed for the Evidence Log.
