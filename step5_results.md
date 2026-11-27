# Step 5 results: Discovery Engine

**Tagged:** 11,351 customer items · **relevant:** 9,961 (88%) · **providers:** {'gemini:gemini-3.5-flash-lite': 11351}

**Quote check:** 99.1% of evidence quotes are copied word for word (others are never shown as quotes).

**India vs abroad:** {'india': 58.8, 'unknown': 40.8, 'international': 0.4} (international items are kept out of the city split).

**Scope:** 949 InstaHelp items are kept out of every number below, because the metric counts core-category bookings only.

## 1. Main reason given, raw vs bias-corrected

Play raw = our star-balanced sample. Play reweighted = what the typical reviewer says (real star mix: 1★ 3%, 2★ 0%, 3★ 1%, 4★ 9%, 5★ 86%).

| main_reason               | tree   |   Play raw % |   Play reweighted % |   app_store % |   consumercomplaints % |   youtube_uc % |   youtube_general % |   competitor_apps % |
|:--------------------------|:-------|-------------:|--------------------:|--------------:|-----------------------:|---------------:|--------------------:|--------------------:|
| trust_quality_convenience | +      |         15.1 |                83.9 |          15.2 |                    0   |           23.1 |                13.2 |                70   |
| price_vs_alternative      | W      |         10.2 |                 3   |           3.2 |                    0.6 |           16.8 |                16.2 |                 7.5 |
| app_booking_friction      | F      |         11   |                 2.3 |           6   |                   11.5 |            3.1 |                 0   |                 0   |
| quality_issue             | F      |         16.9 |                 2.3 |          20.9 |                   23.6 |           14   |                33.8 |                 5   |
| no_show_cancel_delay      | F      |         13.4 |                 2.1 |          23.3 |                   16.6 |            1.4 |                 2.9 |                 2.5 |
| refund_support_issue      | F      |         12.8 |                 1.7 |          10.1 |                   19.7 |            6.6 |                 1.5 |                 2.5 |
| service_not_offered       | C      |          5.6 |                 1.7 |           1.8 |                    0.6 |            4.9 |                 0   |                 0   |
| upsell_hidden_charges     | F      |          9.1 |                 1.5 |           9.2 |                   10.2 |            1.4 |                 1.5 |                 0   |
| pro_inconsistency         | W      |          1   |                 0.6 |           0.3 |                    0   |            0   |                 0   |                 0   |
| damage_safety             | F      |          3.1 |                 0.4 |           9   |                   14   |            3.1 |                 8.8 |                 0   |
| other                     | X      |          1.5 |                 0.4 |           0.4 |                    1.9 |            5.6 |                 4.4 |                10   |
| off_platform_same_pro     | W      |          0.2 |                 0   |           0.6 |                    0.6 |            1.7 |                 2.9 |                 0   |
| no_followup_or_cycle      | C      |          0   |                 0   |           0   |                    0   |            0   |                 0   |                 0   |
| category_unaware          | C      |          0.1 |                 0   |           0   |                    0   |            0.7 |                 0   |                 0   |
| none                      | X      |          0   |                 0   |           0   |                    0.6 |           13.6 |                14.7 |                 0   |
| local_faster_urgent       | W      |          0   |                 0   |           0   |                    0   |            0.3 |                 0   |                 2.5 |
| too_small_job             | W      |          0.1 |                 0   |           0   |                    0   |            3.5 |                 0   |                 0   |

## 2. 'Even when nothing went wrong'

- Items saying they **won't come back or switched away:** 872. Of these, **107 (12%)** give a reason that is NOT a service failure (UC didn't come to mind, lost to an alternative, someone else decides).
- 4-5★ items (happy customers) that still name a gap: 1112 of 2467.
- Items stating what they **expected after the job:** 2381 (23.9% of relevant). By category: {'ac_appliances': 642, 'app_general': 473, 'home_cleaning': 451, 'native_products': 262, 'multiple': 127, 'handyman': 115}

## 2a. Reasons among 4-5★ reviews (happy customers)

| main_reason               |    % |
|:--------------------------|-----:|
| trust_quality_convenience | 53.8 |
| price_vs_alternative      |  9.8 |
| app_booking_friction      |  7.3 |
| no_show_cancel_delay      |  7   |
| quality_issue             |  6.4 |
| service_not_offered       |  5.1 |
| refund_support_issue      |  3.6 |
| upsell_hidden_charges     |  3.4 |
| damage_safety             |  1.3 |
| other                     |  1.1 |
| pro_inconsistency         |  0.7 |
| off_platform_same_pro     |  0.1 |

## 3. What separates people who come back from people who don't

n = 505 came back / regular, 872 won't return or switched.

| main_reason               |   came back / regular % |   won't return / switched % |   gap (left - back) |
|:--------------------------|------------------------:|----------------------------:|--------------------:|
| refund_support_issue      |                     7.5 |                        14.7 |                 7.2 |
| upsell_hidden_charges     |                     6.7 |                        11.7 |                 5   |
| damage_safety             |                     3.4 |                         7.5 |                 4.1 |
| price_vs_alternative      |                     5.7 |                         9.5 |                 3.8 |
| no_show_cancel_delay      |                    16.2 |                        19.3 |                 3.1 |
| quality_issue             |                    26.3 |                        28.7 |                 2.4 |
| other                     |                     0   |                         1.9 |                 1.9 |
| too_small_job             |                     0   |                         0.2 |                 0.2 |
| none                      |                     0.2 |                         0   |                -0.2 |
| no_followup_or_cycle      |                     0.2 |                         0   |                -0.2 |
| service_not_offered       |                     1.8 |                         1.5 |                -0.3 |
| off_platform_same_pro     |                     0.6 |                         0.2 |                -0.4 |
| app_booking_friction      |                     5.1 |                         3.1 |                -2   |
| pro_inconsistency         |                     3.2 |                         0.8 |                -2.4 |
| trust_quality_convenience |                    23   |                         0.9 |               -22.1 |

## 3a. What they use instead (when an alternative is named)

| alternative         |   all relevant % |   won't return / switched % |
|:--------------------|-----------------:|----------------------------:|
| diy                 |              8.6 |                         1   |
| house_help_landlord |              2.2 |                         1   |
| local_provider      |             45.9 |                        48.5 |
| other_app           |             38.4 |                        48.5 |
| postponed_avoided   |              0.6 |                         0   |
| referral_network    |              0.2 |                         0   |
| same_pro_direct     |              4   |                         1   |

## 4. How often public posts state each segment

City, household and how they found UC are rarely written in a review, so those splits rest on few items. The interview screener asks all three directly to fill this gap.

| field         |   known_items |   known_% |   play_store_% |   app_store_% |   consumercomplaints_% |   youtube_uc_% |   youtube_general_% |   competitor_apps_% |
|:--------------|--------------:|----------:|---------------:|--------------:|-----------------------:|---------------:|--------------------:|--------------------:|
| category      |          9078 |      91.1 |           90.3 |          94.9 |                   98.7 |           99.3 |               100   |               100   |
| city_tier     |           356 |       3.6 |            2.8 |           3.3 |                   42   |            5.2 |                 5.9 |                 5   |
| household     |           148 |       1.5 |            0.9 |           4.5 |                    7   |            6.6 |                 1.5 |                10   |
| acquisition   |           104 |       1   |            1   |           1.9 |                    3.2 |            0   |                 1.5 |                 2.5 |
| need_trigger  |           636 |       6.4 |            4.8 |          20.6 |                   22.9 |            4.2 |                 7.4 |                10   |
| alternative   |           960 |       9.6 |            7.6 |          17.7 |                    8.9 |           32.2 |                33.8 |               100   |
| return_signal |          1557 |      15.6 |           13.8 |          37   |                   17.2 |           10.5 |                11.8 |                37.5 |

## 4a. By category: what is over-represented in each segment

Grouped by theme. vs_overall 200 = twice as common as overall. Segments under 30 items are not compared.

| segment                |    n | group                               |   group_items |   share_% |   overall_% |   vs_overall |   complaint_share_% |
|:-----------------------|-----:|:------------------------------------|--------------:|----------:|------------:|-------------:|--------------------:|
| pest_control           |   71 | post_service_durability_warranty    |            18 |      25.4 |         4.1 |          621 |                  72 |
| painting_waterproofing |   81 | post_service_durability_warranty    |            19 |      23.5 |         4.1 |          575 |                  67 |
| handyman               |  417 | too_small_job_minimums              |            21 |       5   |         1.1 |          448 |                  67 |
| native_products        |  387 | post_service_durability_warranty    |            62 |      16   |         4.1 |          393 |                  79 |
| ac_appliances          | 1212 | post_service_durability_warranty    |           187 |      15.4 |         4.1 |          378 |                  70 |
| salon_beauty_women     |  479 | category_unawareness_discovery      |            14 |       2.9 |         0.8 |          361 |                  54 |
| men_grooming           |   57 | unsupported_location_or_service_gap |            10 |      17.5 |         6.3 |          280 |                  56 |
| salon_beauty_women     |  479 | pro_rebooking_preference            |            12 |       2.5 |         1   |          257 |                  54 |
| home_cleaning          | 1179 | too_small_job_minimums              |            34 |       2.9 |         1.1 |          256 |                  59 |
| multiple               |  409 | pro_rebooking_preference            |            10 |       2.4 |         1   |          251 |                  60 |
| spa_massage            |  121 | no_show_rescheduling_delays         |            44 |      36.4 |        15.2 |          239 |                  59 |
| native_products        |  387 | support_and_refund_friction         |           136 |      35.1 |        14.9 |          236 |                  79 |
| salon_beauty_women     |  479 | unsupported_location_or_service_gap |            70 |      14.6 |         6.3 |          233 |                  54 |
| painting_waterproofing |   81 | service_quality_execution_failures  |            29 |      35.8 |        15.6 |          229 |                  67 |
| home_cleaning          | 1179 | service_quality_execution_failures  |           419 |      35.5 |        15.6 |          227 |                  59 |
| handyman               |  417 | upselling_hidden_charges_billing    |            99 |      23.7 |        10.7 |          222 |                  67 |
| home_cleaning          | 1179 | category_unawareness_discovery      |            21 |       1.8 |         0.8 |          220 |                  59 |
| multiple               |  409 | positive_service_delight            |            18 |       4.4 |         2.1 |          213 |                  60 |
| spa_massage            |  121 | positive_service_delight            |             5 |       4.1 |         2.1 |          200 |                  59 |
| spa_massage            |  121 | safety_damage_misconduct            |            13 |      10.7 |         5.6 |          193 |                  59 |
| ac_appliances          | 1212 | upselling_hidden_charges_billing    |           242 |      20   |        10.7 |          187 |                  70 |
| ac_appliances          | 1212 | safety_damage_misconduct            |           125 |      10.3 |         5.6 |          185 |                  70 |
| app_general            | 3453 | app_ux_and_booking_friction         |           660 |      19.1 |        10.4 |          184 |                  58 |
| pest_control           |   71 | no_show_rescheduling_delays         |            18 |      25.4 |        15.2 |          166 |                  72 |
| handyman               |  417 | safety_damage_misconduct            |            38 |       9.1 |         5.6 |          164 |                  67 |
| app_general            | 3453 | other                               |            72 |       2.1 |         1.3 |          163 |                  58 |
| app_general            | 3453 | support_and_refund_friction         |           820 |      23.7 |        14.9 |          160 |                  58 |
| men_grooming           |   57 | safety_damage_misconduct            |             5 |       8.8 |         5.6 |          158 |                  56 |
| multiple               |  409 | service_quality_execution_failures  |            96 |      23.5 |        15.6 |          150 |                  60 |
| men_grooming           |   57 | no_show_rescheduling_delays         |            12 |      21.1 |        15.2 |          138 |                  56 |
| pest_control           |   71 | service_quality_execution_failures  |            14 |      19.7 |        15.6 |          126 |                  72 |
| native_products        |  387 | positive_service_delight            |             9 |       2.3 |         2.1 |          113 |                  79 |
| painting_waterproofing |   81 | no_show_rescheduling_delays         |            11 |      13.6 |        15.2 |           89 |                  67 |

## 4b. By city_tier: what is over-represented in each segment

Grouped by theme. vs_overall 200 = twice as common as overall. Segments under 30 items are not compared.

| segment   |   n | group                               |   group_items |   share_% |   overall_% |   vs_overall |   complaint_share_% |
|:----------|----:|:------------------------------------|--------------:|----------:|------------:|-------------:|--------------------:|
| tier2     | 148 | unsupported_location_or_service_gap |            93 |      62.8 |         6.3 |         1002 |                  56 |
| metro     | 158 | unsupported_location_or_service_gap |            23 |      14.6 |         6.3 |          232 |                  56 |
| metro     | 158 | safety_damage_misconduct            |            19 |      12   |         5.6 |          216 |                  56 |
| metro     | 158 | positive_service_delight            |             6 |       3.8 |         2.1 |          184 |                  56 |
| tier2     | 148 | service_quality_execution_failures  |            16 |      10.8 |        15.6 |           69 |                  56 |
| tier2     | 148 | no_show_rescheduling_delays         |            14 |       9.5 |        15.2 |           62 |                  56 |

## 4c. By household: what is over-represented in each segment

Grouped by theme. vs_overall 200 = twice as common as overall. Segments under 30 items are not compared: couple (n=4), elderly_parents (n=25), owner (n=2), renter (n=13), single_or_bachelor (n=6).

| segment     |   n | group                       |   group_items |   share_% |   overall_% |   vs_overall |   complaint_share_% |
|:------------|----:|:----------------------------|--------------:|----------:|------------:|-------------:|--------------------:|
| family_kids |  76 | positive_service_delight    |             6 |       7.9 |         2.1 |          383 |                  68 |
| family_kids |  76 | safety_damage_misconduct    |            11 |      14.5 |         5.6 |          260 |                  68 |
| family_kids |  76 | no_show_rescheduling_delays |            16 |      21.1 |        15.2 |          138 |                  68 |

## 4d. By acquisition: what is over-represented in each segment

Grouped by theme. vs_overall 200 = twice as common as overall. Segments under 30 items are not compared: instahelp_first (n=2), referral_wom (n=8), urgent_search (n=9).

| segment   |   n | group                            |   group_items |   share_% |   overall_% |   vs_overall |   complaint_share_% |
|:----------|----:|:---------------------------------|--------------:|----------:|------------:|-------------:|--------------------:|
| ad_offer  |  77 | upselling_hidden_charges_billing |            12 |      15.6 |        10.7 |          146 |                  71 |
| ad_offer  |  77 | no_show_rescheduling_delays      |            17 |      22.1 |        15.2 |          145 |                  71 |
| ad_offer  |  77 | app_ux_and_booking_friction      |            11 |      14.3 |        10.4 |          137 |                  71 |

## 5. Ranked opportunities

Reach = half bias-corrected Play share + half share in the other 5 customer sources. Strengths (+) and leftovers (X) are left out of the ranking.

|    | name                                                   | node   | went_wrong   |   items |   share_play_reweighted_% |   share_other_sources_% |   reach |   leverage |   controllability |   confidence |   score |
|---:|:-------------------------------------------------------|:-------|:-------------|--------:|--------------------------:|------------------------:|--------:|-----------:|------------------:|-------------:|--------:|
|  1 | Inaccessible Customer Support & Escalation Bottlenecks | F      | True         |    1268 |                       9.8 |                    11.1 |    0.75 |          2 |                 3 |         1    |    4.5  |
|  2 | Poor Job Execution & Skill Gaps                        | F      | True         |    1334 |                      10.8 |                    15.8 |    0.96 |          2 |                 2 |         1    |    3.84 |
|  3 | No-Shows, Delays, & Unwanted Rescheduling              | F      | True         |    1300 |                       9.4 |                    18.4 |    1    |          2 |                 2 |         0.83 |    3.32 |
|  4 | App Navigation, Payment & Map Technical Friction       | F      | True         |     887 |                       9.9 |                     6.1 |    0.58 |          2 |                 3 |         0.67 |    2.33 |
|  5 | High Perceived Costs vs Local Alternatives             | W      | True         |     897 |                      14.5 |                     7.7 |    0.8  |          3 |                 1 |         0.83 |    1.99 |
|  6 | Property Damage, Safety Concerns & Misconduct          | F      | True         |     475 |                       2.6 |                    11.7 |    0.51 |          2 |                 2 |         0.83 |    1.69 |
|  7 | Post-Service Failures & Warranty Friction              | F      | True         |     348 |                       1.4 |                     7.5 |    0.32 |          2 |                 3 |         0.83 |    1.59 |
|  8 | Surprise Charges & On-Site Price Escalation            | F      | True         |     912 |                       8   |                     8.2 |    0.58 |          2 |                 2 |         0.67 |    1.55 |
|  9 | Service or location not available                      | C      | False        |     535 |                      10.3 |                     3.5 |    0.5  |          3 |                 1 |         0.5  |    0.75 |
| 10 | Inability to Rebook Preferred Professionals            | W      | False        |      83 |                       3.1 |                     0.5 |    0.13 |          3 |                 3 |         0.25 |    0.29 |
| 11 | Can't find a service UC offers                         | C      | False        |      69 |                       1.2 |                     1   |    0.08 |          3 |                 3 |         0.25 |    0.18 |
| 12 | Small jobs don't seem worth booking                    | W      | False        |      96 |                       0.7 |                     1.3 |    0.07 |          3 |                 2 |         0.25 |    0.11 |
| 13 | Off-Platform Direct Hiring & Pro Bypass                | W      | False        |      36 |                       0.1 |                     1.1 |    0.04 |          3 |                 3 |         0.25 |    0.09 |
| 14 | Missing Periodic Maintenance & Rebooking Reminders     | C      | False        |       6 |                       0   |                     0.1 |    0    |          3 |                 3 |         0.25 |    0    |

### Quotes for the top 3

**1. Inaccessible Customer Support & Escalation Bottlenecks**: they are just going to treat you as their ginni pig ! horrible horrible support | every time we needt explain the issue from strating, after 3/4 time they will stop responding to msges.

**2. Poor Job Execution & Skill Gaps**: They don’t have trained technicians at all now. | The technician who visited my home did absolutely no proper service or repair work... suggested getting the actual repair work done from an outside service provider.

**3. No-Shows, Delays, & Unwanted Rescheduling**: after waiting all day commitment he had not visited the place. | The vendor I had booked for a service refused to deliver at the last minute


## 5b. Opportunities the brief allows (nothing went wrong, fixable from the customer side)

9 of 14 ranked themes are service failures or need banned fixes (pricing, pro management). They stay visible above as context, but the brief rules them out as the problem. The eligible themes are small in public data, which is the brief's second bias (people who quietly don't come back leave no trace), so the interviews test them.

|    | name                                               | node   | went_wrong   |   items |   share_play_reweighted_% |   share_other_sources_% |   reach |   leverage |   controllability |   confidence |   score |
|---:|:---------------------------------------------------|:-------|:-------------|--------:|--------------------------:|------------------------:|--------:|-----------:|------------------:|-------------:|--------:|
| 10 | Inability to Rebook Preferred Professionals        | W      | False        |      83 |                       3.1 |                     0.5 |    0.13 |          3 |                 3 |         0.25 |    0.29 |
| 11 | Can't find a service UC offers                     | C      | False        |      69 |                       1.2 |                     1   |    0.08 |          3 |                 3 |         0.25 |    0.18 |
| 12 | Small jobs don't seem worth booking                | W      | False        |      96 |                       0.7 |                     1.3 |    0.07 |          3 |                 2 |         0.25 |    0.11 |
| 13 | Off-Platform Direct Hiring & Pro Bypass            | W      | False        |      36 |                       0.1 |                     1.1 |    0.04 |          3 |                 3 |         0.25 |    0.09 |
| 14 | Missing Periodic Maintenance & Rebooking Reminders | C      | False        |       6 |                       0   |                     0.1 |    0    |          3 |                 3 |         0.25 |    0    |

## 5a. Why people come back (strengths, not ranked)

| name                                         |   items |   share_play_reweighted_% |   share_other_sources_% |
|:---------------------------------------------|--------:|--------------------------:|------------------------:|
| High Satisfaction & Consistent Service Value |     176 |                      16.8 |                     5.4 |