# Step 3 result: data collected (26 Nov 2026)

**19,343 raw items → 11,687 relevant after cleaning**, from 7 permitted sources. 8,061 of them have 15+ words, so there's enough content to tag well.

| Source | How | Raw | After dedupe | After length (6+ words) | **Relevant** | 15+ words | Dates |
|---|---|---|---|---|---|---|---|
| Play Store, UC app | `google-play-scraper`, **3,000 newest per star rating** | 15,000 | 12,271 | 9,597 | **9,591** | 6,401 | 2022-03 → 2026-11 |
| App Store, UC app | Apple's public review feed (2 sort orders) | 985 | 956 | 849 | **848** | 740 | 2017-09 → 2026-11 |
| consumercomplaints.in | Company page, every complaint it lists (`robots.txt` allows) | 168 | 168 | 167 | **167** | 162 | 2016-12 → 2026-11 |
| YouTube: UC videos | YouTube API, 24 customer-side videos | 1,553 | 1,395 | 910 | **391** | 207 | 2021-11 → 2026-11 |
| YouTube: general home-service videos | YouTube API, 18 videos not about UC | 1,194 | 1,053 | 672 | **256** | 124 | 2022-12 → 2026-11 |
| Other apps' reviews mentioning UC | Snabbit, NoBroker (×2), Sulekha, Justdial: only reviews containing "urban" | 125 | 125 | 122 | **122** | 115 | 2019-12 → 2026-11 |
| UC shareholder letters and earnings calls | 5 public filings, customer-related paragraphs | 318 | 312 | 312 | **312** | 312 | 2026-05 → 2026-10 |
| **Total** | | **19,343** | **16,280** | **12,629** | **11,687** | **8,061** | |

Full table: `data/source_counts.csv`. Cleaned data: `data/filtered_data.csv`. Raw files stay local in `data/raw/`, which isn't committed.

## What cleaning did
- **Removed duplicates:** 3,063 identical texts (mostly "good service"-type Play reviews).
- **Personal data removed:**
  - phone numbers, emails/UPI IDs, order IDs and flat or house numbers;
  - complainants' names and the **address** field on complaints, which are never saved;
  - from addresses, only a known city name was kept, for the city split (60 of 168 complaints).
- **Off-topic YouTube removed:** stock and IPO talk, and "how do I join UC as a beautician" comments, because those come from investors and workers, not customers.

## The bias the data already shows (for step 5 reweighting)
| Star rating | All UC Play ratings (real mix, 2.15M ratings) | Our cleaned sample |
|---|---|---|
| 1★ | 2.9% | 2,627 (27%) |
| 2★ | 0.4% | 2,530 (26%) |
| 3★ | 1.1% | 2,100 (22%) |
| 4★ | 9.4% | 1,419 (15%) |
| 5★ | **86.2%** | 913 (10%) |

**Our sample is deliberately complaint-heavy,** so we hear enough reasons from unhappy reviewers. Most real customers rate 5★, though. In step 5 every share gets **reweighted to the real mix**, and we read 4–5★ reviews separately, as the **"happy but still didn't come back"** lens.

## Limitations (these go in the Evidence Log)
1. **Reddit wasn't used.** It blocks access without a login, its `robots.txt` forbids scraping, and we didn't set up the official API.
2. **Trustpilot and Quora weren't used:** their `robots.txt` forbids it.
3. **The National Consumer Helpline dashboard needs a login**, so it was skipped.
4. **Voxya** loads its pages with JavaScript and holds only ~80 UC complaints, so it was skipped.
5. **consumercomplaints.in lists only its 168 most recent UC complaints**, though it says about 1,549 exist. We took all 168.
6. **The general home-service YouTube lens is small and noisy** (256 items, some about makeup or plumbing techniques). The AI relevance step will thin it further, so the **silent-non-returner evidence leans on interviews** (step 7).
7. **Competitor reviews mentioning UC are only 122,** but they come straight from people comparing or switching.
8. **Some Play reviews come from UC's UAE and Singapore users** (e.g. prices in "Dhs"). The AI will tag `market` so we can keep India only.
9. Play 2★ and 3★ reviews go back to 2022 because there are few of them, while 1★ and 5★ cover only recent months (Jul–Nov 2026). Dates are kept, so we can check whether themes change over time.

## Next: step 4, the golden set
About 24 items chosen **by keyword rules (no AI)** across sources, star ratings and categories. **You label them by hand** before the engine runs.
