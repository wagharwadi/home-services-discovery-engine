# Step 6: putting the Discovery Engine online

**Done 28 Nov:** live at https://home-services-discovery.streamlit.app/?embed=true (use this link: the plain one shows the owner's GitHub badge). Repo: private, branch `master`. Secrets: `GEMINI_API_KEY` only; Groq can be added later under the app's Settings → Secrets.

**Host:** Streamlit Community Cloud (free). Decided 27 Nov: the Groww app keeps its Render hours, so UC goes on a separate host.

**Do this only after** tagging is finished, the themes are reviewed and `engine_data.py` has been re-run, so the first public version is the real one.

## What is ready
| Piece | File | Checked |
|---|---|---|
| Lean install list (only what the dashboard needs) | `requirements.txt` (pipeline extras in `requirements-pipeline.txt`) | Fresh install + full app run: 4 tabs, all splits, no errors (27 Nov) |
| Bias-correction star counts allowed online | `.gitignore` lets through only `data/raw/play_store_meta.json` (app-level numbers, no reviews) | `git check-ignore` |
| Keep-awake: a headless browser opens the app every 4 hours and clicks "wake up" if it's asleep | `.github/workflows/keep-awake.yml` + `.github/keep_awake.py` | Locally against the dashboard: found the headline. The wake-button path can only be tested online |
| Free-quota guard | `streamlit_app.py`: 12 AI calls per visitor session, 250 per day | — |

## What stays private (never pushed)
`.env` (API keys) · `data/raw/` reviews and comments as collected · `data/logs/` · `interview_answers/`, `survey_answers/`, `user_test_answers/` · `sources/` (filings PDFs) · the brief PDF · images.

## Steps on deploy day (about 15 minutes)
1. **You:** create an empty GitHub repository (private is fine). Pick a neutral name with no UC logo or branding, e.g. `home-services-discovery-engine`.
2. **Me, with your OK:** check that nothing private is staged, make the first commit, and push.
3. **You:** at share.streamlit.io, sign in with GitHub, then **Create app**:
   - repository: the new one · branch: `master` · main file: `streamlit_app.py`
   - **Advanced settings:** Python **3.13** · **Secrets:** paste these lines yourself, with your own keys:
     ```
     GEMINI_API_KEY = "..."
     GROQ_API_KEY = "..."
     ```
   - **App URL:** pick a custom one **without your name** (the deck must not show the Fellow's name), e.g. `home-services-discovery.streamlit.app`.
4. **Me:** open the live app and check every tab, then put its link into `keep-awake.yml` (`APP_URL`), push, and run the workflow once by hand from the Actions tab.
5. **Me:** add the link to the Evidence Log, the README and the deck.

*Optional:* give the live app its own Gemini key from a second Google project, so mentor questions and pipeline runs don't share the same 500-a-day limit.
