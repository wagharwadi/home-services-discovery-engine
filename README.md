# Home-services Discovery Engine

**Question:** why don't customers book again within 90 days of a completed home-service booking, and which of those reasons can a customer-side product fix?

**Prepared by:** Shrirang Bhale (NextLeap fellow)

*Educational student project, built on public data only. No customer personal data is stored here.*

- **Live dashboard:** https://home-services-discovery.streamlit.app/?embed=true
- **MVP, Ghar Next** (what your home needs next, right after the first booking; `mvp_app.py` + `web_next/`, agent eval in [`ghar_eval.md`](ghar_eval.md)): https://ghar-fix.streamlit.app/?embed=true
- **AI Evidence Log** (sources, prompts, golden set, AI corrections): https://home-services-discovery.streamlit.app/evidence_log?embed=true (source: [`evidence_log.md`](evidence_log.md))

## What it does
1. **Collects** public customer voice: app-store reviews, YouTube comments, consumer-complaint posts, other apps' reviews that mention the company, and the company's own shareholder letters (`collect/`). 19,343 raw items, of which 11,687 are relevant after cleaning (`clean_filter.py`).
2. **Tags** every customer item with one fixed prompt: relevance, category, whether they came back, what they used instead, the main reason, household, city and channel (`step5_extract.py`).
3. **Checks the AI's evidence:** a second pass keeps "came back / won't return" and "what triggered the need" only when the AI can quote the exact words; otherwise the value becomes unknown (`step5_verify.py`).
4. **Groups** reasons into themes: the AI proposes them, a human reviews them, then every item is assigned (`step5_themes.py`, `data/themes.json`).
5. **Corrects for two biases** and **ranks opportunities** (`step5_analyze.py`):
   - *Star bias:* the Play Store sample was taken evenly by star rating, so results are reweighted to the app's real rating mix.
   - *Loud-minority bias:* people who quietly stop booking rarely post, so "nothing went wrong" reasons are flagged as hypotheses for interviews, not findings.
   - Comparisons by category, city, household and acquisition channel are shown only for groups of 30+ items, with coverage reported.
6. **Shows it** in a Streamlit dashboard (`streamlit_app.py`), built from `data/engine_items.csv` by `engine_data.py`.

## Run it locally
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```
The dashboard works without API keys. The "Ask the data" tab needs `GEMINI_API_KEY` (and optionally `GROQ_API_KEY`) in `.env` or `.streamlit/secrets.toml`. To re-run the pipeline, install `requirements-pipeline.txt`.

## What stays out of this repository
API keys, reviews and comments as collected (`data/raw/`), run logs, interview, survey and user-test answers, and source PDFs.
