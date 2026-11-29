"""Turns evidence_log.md into AI_Evidence_Log_UrbanCompany.docx (to upload to Google Drive as a view-only Google Doc).
Handles what the log uses: headings, paragraphs, nested bullets, numbered lists, pipe tables, **bold**, *italic*,
`code` and links (bare URLs and [text](url) become clickable).
Run: python make_evidence_docx.py
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "evidence_log.md", ROOT / "AI_Evidence_Log_UrbanCompany.docx"
INK, PURPLE, MUTED = RGBColor(0x0F, 0x0F, 0x0F), RGBColor(0x6E, 0x42, 0xE5), RGBColor(0x5C, 0x5C, 0x5C)
TOKEN = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|https?://[^\s)|]+)")


def add_link(par, url, text):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                             is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rid)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    for tag, val in (("w:color", "6E42E5"), ("w:u", "single")):
        el = OxmlElement(tag)
        el.set(qn("w:val"), val)
        rpr.append(el)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    link.append(run)
    par._p.append(link)


def inline(par, text, bold=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            inline(par, part[2:-2], bold=True)
        elif part.startswith("`") and part.endswith("`"):
            r = par.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
            r.bold = bold
        elif part.startswith("[") and "](" in part:
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            add_link(par, url, label)
        elif part.startswith("http"):
            add_link(par, part, part)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = par.add_run(part[1:-1])
            r.italic = True
            r.bold = bold
        else:
            r = par.add_run(part)
            r.bold = bold


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_fill)
    tcpr.append(sh)


def add_table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r if c)]
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for i, r in enumerate(cells):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
            inline(cell.paragraphs[0], r[j] if j < len(r) else "", bold=(i == 0))
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9.5)
            if i == 0:
                shade(cell, "F1ECFF")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    st.paragraph_format.space_after = Pt(4)
    for name, size, color in (("Title", 22, INK), ("Heading 1", 15, PURPLE), ("Heading 2", 12.5, INK)):
        s = doc.styles[name]
        s.font.name = "Calibri"
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = color
    lines = SRC.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            add_table(doc, block)
            continue
        if line.startswith("# "):
            doc.add_paragraph(line[2:], style="Title")
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            doc.add_heading(line[4:], level=2)
        elif re.match(r"\s*[-*] ", line):
            depth = (len(line) - len(line.lstrip())) // 2
            style = ["List Bullet", "List Bullet 2", "List Bullet 3"][min(depth, 2)]
            p = doc.add_paragraph(style=style)
            p.paragraph_format.space_after = Pt(2)
            inline(p, re.sub(r"^\s*[-*] ", "", line))
        elif re.match(r"\s*\d+\. ", line):
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.space_after = Pt(2)
            inline(p, re.sub(r"^\s*\d+\. ", "", line))
        else:
            p = doc.add_paragraph()
            if stripped.startswith("*") and stripped.endswith("*") and not stripped.startswith("**"):
                r = p.add_run(stripped.strip("*"))
                r.italic = True
                r.font.color.rgb = MUTED
            else:
                inline(p, stripped)
        i += 1
    doc.core_properties.author = "NextLeap fellow"
    doc.core_properties.title = "AI Evidence Log: Urban Company 90-day rebook rate"
    doc.save(OUT)
    print("saved", OUT.name)


if __name__ == "__main__":
    main()
