#!/usr/bin/env python3
"""Build examples/after/deck.pptx from deck.md (titles and bullets only) to exercise deck_check.py on PPTX.

Usage: python examples/after/make_pptx.py   (from the skill folder; needs python-pptx)
"""
import os, re, sys
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt, Emu

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "scripts"))
from deck_plan import parse, REF  # noqa: E402

meta, gov, slides, _, _ = parse(open(os.path.join(here, "deck.md"), encoding="utf-8").read())
prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 13.333 x 7.5 in, 16:9
layout = prs.slide_layouts[1]  # title and content
for s in slides:
    sl = prs.slides.add_slide(layout)
    title, body = sl.shapes.title, sl.placeholders[1]
    title.left, title.top, title.width, title.height = Emu(685800), Emu(457200), Emu(10820400), Emu(1371600)
    body.left, body.top, body.width, body.height = Emu(685800), Emu(2057400), Emu(10820400), Emu(4114800)
    title.text = REF.sub("", s["title"]).strip()
    for p in title.text_frame.paragraphs:
        for r in p.runs:
            r.font.size, r.font.bold = Pt(30), True
    tf = body.text_frame
    tf.clear()
    for k, b in enumerate(s["bullets"] or [" "]):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.text = REF.sub("", b).strip()
        for r in p.runs:
            r.font.size = Pt(20)
            r.font.color.rgb = RGBColor(0x1C, 0x1C, 0x1A)
out = os.path.join(here, "deck.pptx")
prs.save(out)
print(f"wrote {os.path.relpath(out)}: {len(slides)} slides")
