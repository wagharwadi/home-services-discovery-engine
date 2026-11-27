"""Urban Company public filings (shareholder letters + earnings-call transcripts) -> paragraph-sized items.

Only paragraphs about customers are kept (repeat, retention, frequency, new users, categories, trust, quality,
cities): this is the company's own view, used to compare with what customers say. PDFs: sources/public_filings/.
Run: python collect/filings.py      (needs pymupdf)
"""
import re
from pathlib import Path

import pymupdf

from common import ROOT, save

DOCS = {
    "UC_Shareholder_Letter_Q4_FY26.pdf": ("2026-05-08", "https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/Urban_Company_Shareholders'_Letter_and_Results_Q4_FY26.pdf"),
    "UC_Earnings_Call_Transcript_Q4_FY26.pdf": ("2026-05-08", "https://uc-investor-reports.s3.amazonaws.com/Urban_Company_Earnings_Call_Transcript_Q4_FY26.pdf"),
    "UC_Shareholder_Letter_Q1_FY27.pdf": ("2026-08-01", "https://www.medianama.com/wp-content/uploads/2026/08/Urban_Company_Shareholders_Letter_and_Results_Q1_FY27.pdf"),
    "UC_Shareholder_Letter_Q2_FY27.pdf": ("2026-10-16", "https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/Urban_Company_Shareholders'_Letter_and_Results_Q2_FY27.pdf"),
    "UC_Earnings_Call_Transcript_Q2_FY27.pdf": ("2026-10-16", "https://nsearchives.nseindia.com/corporate/URBANCO_17102026193006_Urban_Company_Transcript_16102026.pdf"),
}
ABOUT_CUSTOMERS = re.compile(r"repeat|retention|retain|cohort|frequen|new user|first-time|habit|subscri|wallet|"
                             r"categor|trust|quality|reliab|tier 2|word of mouth|consumer|customer|household|"
                             r"time to return|churn|assortment|rebook", re.I)

rows = []
for name, (date, url) in DOCS.items():
    doc = pymupdf.open(ROOT / "sources" / "public_filings" / name)
    text = "\n".join(p.get_text() for p in doc)
    # rebuild paragraphs: PDF text is line-wrapped, paragraphs end with a full stop / question mark
    flat = re.sub(r"[ \t]+", " ", re.sub(r"-\n(?=[a-z])", "", text))
    paras = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n|(?<=[.?:])\s*\n(?=[A-Z•●Q])", flat)]
    kept = 0
    for i, p in enumerate(paras):
        if len(p.split()) < 25 or not ABOUT_CUSTOMERS.search(p):
            continue
        kept += 1
        rows.append({"source": "uc_filings", "item_id": f"{name[:-4]}#{i}", "date": date, "url": url,
                     "rating": "", "context": name[:-4].replace("_", " "), "text": p[:2500]})
    print(f"  {name}: {len(paras)} paragraphs, kept {kept}")

save(rows, "uc_filings")
