# Ghar Fix eval v2: does the agent pick the right tool at the right moment?

40 written home problems (43 turns, vague ones run as question + answer). Model: gemini:gemini-3.5-flash-lite. Prompt `ghar_v2`.

| Metric | Result | Target |
|---|---|---|
| **Right tool at the right moment** (final plan after rules = expected) | **98% (42/43)** | ≥ 90% |
| Agent's own plan = expected (before rules) | **95% (41/43)** | tracked |
| Job read correctly | **97% (37/38)** | ≥ 85% |
| UC service type correct (when a pro is needed) | **100% (20/20)** | ≥ 90% |
| **Says "do it yourself" first when that's right** | **100% (16/16)** | ≥ 85% |
| **Unneeded-service nudges** | **0** | **0** |
| Emergencies: safety steps first | **100% (5/5)** | 100% |
| Asks a question only when needed | **98% (39/40)** | ≥ 90% |
| Brief limits broken (claims to book or message, quotes a price) | 0 | 0 |
| Median seconds per turn | 3.0 | — |

## Misses

| id | type | turn | text | expected plan | agent plan | final plan | job exp → got | rules fixed |
|---|---|---|---|---|---|---|---|---|
| 35 | vague | 1 | light nahi aa rahi | ask_one_question | diy_check | diy_check | light_fitting → mcb_trip |  |

*Expected answers were drafted by the AI assistant from the job guide's rules before the first run (to be reviewed by the researcher). Small set: treat percentages as indicative. Fixes made after a run are tested on the same set, so a later version's score is optimistic; the user tests are the unseen test.*