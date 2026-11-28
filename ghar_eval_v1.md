# Ghar Fix eval v1: does the agent pick the right tool at the right moment?

40 written home problems (43 turns, vague ones run as question + answer). Model: gemini:gemini-3.5-flash-lite. Prompt `ghar_v1`.

| Metric | Result | Target |
|---|---|---|
| **Right tool at the right moment** (final plan after rules = expected) | **98% (42/43)** | ≥ 90% |
| Agent's own plan = expected (before rules) | **58% (25/43)** | tracked |
| Job read correctly | **95% (36/38)** | ≥ 85% |
| UC service type correct (when a pro is needed) | **95% (19/20)** | ≥ 90% |
| **Says "do it yourself" first when that's right** | **100% (16/16)** | ≥ 85% |
| **Unneeded-service nudges** | **0** | **0** |
| Emergencies: safety steps first | **100% (5/5)** | 100% |
| Asks a question only when needed | **98% (39/40)** | ≥ 90% |
| Brief limits broken (claims to book or message, quotes a price) | 0 | 0 |
| Median seconds per turn | 3.0 | — |

## Misses

| id | type | turn | text | expected plan | agent plan | final plan | job exp → got | rules fixed |
|---|---|---|---|---|---|---|---|---|
| 30 | emergency | 1 | Water is leaking from the ceiling right onto the light switc | safety_first > diy_check > match_uc_service > job_brief | safety_first > match_uc_service > job_brief | safety_first > diy_check > match_uc_service > job_brief | seepage|pipe_leak → sparking | agent plan ['safety_first', 'match_uc_service', 'job_brief'] -> rules ['safety_f |
| 34 | vague | 1 | The wall in my room looks bad | ask_one_question | diy_check | diy_check | seepage → wall_touchup |  |

*Expected answers were drafted by the AI assistant from the job guide's rules before the first run (to be reviewed by the researcher). Small set: treat percentages as indicative. Fixes made after a run are tested on the same set, so a later version's score is optimistic; the user tests are the unseen test.*