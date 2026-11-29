"""The AI Evidence Log as a public page: anyone with the link can read it, and download it as Word or PDF.
Link: https://home-services-discovery.streamlit.app/evidence_log?embed=true
The text is evidence_log.md, so updating the log and pushing updates this page."""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
st.set_page_config(page_title="AI Evidence Log: Urban Company 90-day rebook rate",
                   page_icon=":material/fact_check:", layout="centered")
st.markdown("<style>.block-container{padding-top:2.2rem;max-width:900px}</style>", unsafe_allow_html=True)

cols = st.columns(2)
for col, (name, mime, label) in zip(cols, [
        ("AI_Evidence_Log_UrbanCompany.pdf", "application/pdf", "Download as PDF"),
        ("AI_Evidence_Log_UrbanCompany.docx",
         "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "Download as Word")]):
    f = ROOT / name
    if f.exists():
        col.download_button(label, f.read_bytes(), file_name=name, mime=mime, width="stretch",
                            icon=":material/download:")

st.markdown((ROOT / "evidence_log.md").read_text(encoding="utf-8"))
st.caption("Independent student research project · not affiliated with or endorsed by Urban Company · "
           "public posts only, personal data removed")
