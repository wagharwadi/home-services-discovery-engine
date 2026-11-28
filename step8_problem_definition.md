# Step 8: problem definition (locked 28 Nov)

**Problem:** occasional Urban Company customers whose first job was a long-cycle service don't think of UC for their next, *different* home job. They don't know UC covers it, and the building or a WhatsApp group is the faster habit. This happens even when their UC job went fine.

**Decision:** option B, with option A (remember when it's due) as a secondary feature. The options and scoring are in `step8_problem_options.md`.

## The definition

| Part | Locked |
|---|---|
| **Segment** | Occasional customers whose anchor booking was a **long-cycle job** (AC, cleaning, plumbing, pest control, painting). They handle their next home job through the building or a local contact. Over-represented in the survey: people who found UC in an emergency (1 of 7 came back), people outside the metros (3 of 11), and people who have booked only one type of service (3 of 10). |
| **Journey scenario** | P6, Bhopal: books a kitchen deep clean before Diwali, and the work is fine. Then come a wall touch-up (a painter named by three people in the society group), an AC service (the local shop's "AC guy") and a leaking flush (a plumber from the WhatsApp group). UC crossed her mind "ek second ke liye". "Group mein poochh lo, sab bata dete hain. UC mein kisko poochhun?" |
| **Product outcome** | More anchored customers complete a **booking in a different service within 90 days** (metric tree: C1 knows UC does it, C3 thinks of UC first). Secondary: customers know when a recurring service is next due (C2). |
| **Root cause** | Customers file UC under the one job they booked. When a different job comes up, often urgent or small, nothing links it to UC. The fastest route they know is the building or a group. |
| **Existing workarounds** | The society WhatsApp group, the guard's number, the pro's personal number, the brand's service centre, a spouse or DIY, or putting the job off for months (P5's balcony seepage, P6's terrace). |
| **User value** | Know what the job is and whether it really needs a pro, get it done without asking around, know what to expect, and not lose track of what's due. |
| **Business case** | 83% of UC's FY26 net transaction value came from retained customers (Q1 FY27 letter). UC names "expanding assortment into underpenetrated categories" and repeat behaviour "beyond base service SKUs" as growth levers (Q1 and Q2 FY27). This problem is cross-category repeat. |

## How the thinking moved (the brief asks to show this)

| Stage | What we believed |
|---|---|
| **Metric (step 2)** | 90 days is shorter than most categories' cycle, so long-cycle anchors can only return through a **different** service. Nine hypotheses, H1–H9. |
| **AI discovery (step 5)** | Public posts are mostly failures; only 12% of leavers give a reason where nothing went wrong. Of the opportunities the brief allows, the biggest in public data were small jobs (96 items) and the preferred pro (83). "Can't find a service UC offers" had 69 items; reminders had only 6. |
| **Interviews and survey (step 7)** | 18 of 20 later jobs went elsewhere, though UC offers all of them. All 6 people didn't know at least one service UC offers. 5 of 6 wanted a reminder. The survey's clearest split: 14 of 14 who open UC first came back, against 1 of 11 who ask someone first. |
| **Problem (step 8)** | Cross-category discovery (H1 confirmed and widened), with due-date memory (H8) as a feature. Small jobs (H4) and off-app hiring (H2) are real, but their levers are banned. |

## What the MVP must do (input to step 9)

1. **Take a home problem in the customer's own words** (English, Hindi or Hinglish), e.g. "seepage on the balcony wall" or "cockroaches in the kitchen".
2. **Work out the job**:
   - what it is and how urgent it is;
   - whether the customer can safely do it themselves (no electrical or gas work), or needs a pro;
   - whether it's a type of service UC offers. The list of services is written by us, not scraped.
3. **Help them get it done**: what to tell the pro, what to ask, and what to expect.
4. **Feature A:** if the job is recurring (AC, pest control, water purifier, deep clean), offer to add the next due date to the customer's own calendar.
5. **Hard limits from the brief:** never book, never message UC or a pro, never act on an account, never scrape UC. It works only from what the customer says plus public information.
6. **Guardrail:** say "you can do this yourself" when that's true, and never push an extra service. Both are measured in step 10 (right tool at the right moment; no nudging toward unneeded services).
