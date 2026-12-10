#!/usr/bin/env python3
"""Plain text to a clean Word document: Times New Roman, title 20pt, section titles 16pt, body 14pt, no bold/italics.

usage: export_docx.py in.txt out.docx [--font "Times New Roman"] [--title 20] [--section 16] [--body 14]

Input: first non-empty line is the title. Lines starting with '# ' are section titles. Blank lines separate paragraphs.
"""
import argparse
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn


def style_run(r, font, size):
    r.font.name = font; r.font.size = Pt(size); r.bold = False; r.italic = False
    rpr = r._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    for att in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(att), font)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--font", default="Times New Roman")
    ap.add_argument("--title", type=float, default=20)
    ap.add_argument("--section", type=float, default=16)
    ap.add_argument("--body", type=float, default=14)
    a = ap.parse_args()

    text = open(a.src, encoding="utf-8").read().strip("\n")
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(1)
    normal = doc.styles["Normal"]; normal.font.name = a.font; normal.font.size = Pt(a.body)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), a.font)

    lines = text.split("\n")
    first = next(i for i, l in enumerate(lines) if l.strip())
    p = doc.add_paragraph(); style_run(p.add_run(lines[first].strip().lstrip("# ")), a.font, a.title)
    p.paragraph_format.space_after = Pt(12)

    para = []
    def flush():
        if para:
            q = doc.add_paragraph(); style_run(q.add_run(" ".join(x.strip() for x in para)), a.font, a.body)
            q.paragraph_format.space_after = Pt(8); para.clear()

    for l in lines[first + 1:]:
        if not l.strip():
            flush()
        elif l.startswith("# "):
            flush()
            h = doc.add_paragraph(); style_run(h.add_run(l[2:].strip()), a.font, a.section)
            h.paragraph_format.space_before = Pt(10); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True
        else:
            para.append(l)
    flush()
    doc.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
