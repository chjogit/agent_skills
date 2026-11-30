#!/usr/bin/env python3
"""Check a logo reference board and compare drafts with it. Standard library only.

Usage: python board_check.py <board.md> [drafts/ | draft.svg ...]
A board collects 3 or more references on the same axes a gallery files logos under (logggos.club uses
industry, typography style, colour and shape/letter tags), then names the axes the new mark will differ on.

board.md
  # 레퍼런스 보드: KIRI
  ## 참고
  - Name | https://... | style: sans-serif, uppercase, extended | color: blue | tags: circle, letter k | 배울 점: ...
  ## 다르게 할 축
  - shape: 같은 업종 레퍼런스 대부분이 circle이라 hexagon으로
Axes: style (case, width, italic, serif ...), color (one family), tags (shapes and 'letter x').
Drafts are logo_gen.py SVGs: their data-logo-tags give shape, letter, color, case, width.

  FAIL  fewer than 3 references, a reference without a URL, or missing style / color / tags
  FAIL  an image embedded in the board (link to references, do not copy other brands' logos into your files)
  FAIL  no '다르게 할 축' (differ-on) line, or one whose axis is not shape / letter / color / case / width
  FAIL  a draft that claims to differ on an axis but has the value most references share
  FAIL  a draft with the same shape, letter and color family as one reference (too close to it)
  WARN  a draft that matches the references' most common value on every axis (blends in)
Prints the most common value per axis next to each draft's value. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

AXES = ("shape", "letter", "color", "case", "width")
SHAPES = {"circle", "square", "triangle", "pentagon", "hexagon", "star", "arrow", "wave", "cube"}
CASES = {"uppercase": "upper", "lowercase": "lower", "titlecase": "title"}
WIDTHS = {"condensed", "extended"}


def section(text, title):
    m = re.search(rf"^##[^\n]*{title}[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def parse_ref(line):
    cells = [c.strip() for c in line.lstrip("- ").split("|")]
    ref = {"name": cells[0], "url": next((c for c in cells if re.match(r"https?://", c)), ""), "raw": line}
    fields = {}
    for c in cells[1:]:
        if ":" in c and not c.startswith("http"):
            k, v = c.split(":", 1)
            fields[k.strip().lower()] = [x.strip().lower() for x in v.split(",") if x.strip()]
    ref["missing"] = [k for k in ("style", "color", "tags") if not fields.get(k)]
    style, tags = fields.get("style", []), fields.get("tags", [])
    ref["axes"] = {
        "shape": next((t for t in tags if t in SHAPES), "none"),
        "letter": next((t.split()[-1].upper() for t in tags if t.startswith("letter ")), "none"),
        "color": (fields.get("color") or ["none"])[0],
        "case": next((CASES[s] for s in style if s in CASES), "upper" if "uppercase" in style else "mixed"),
        "width": next((s for s in style if s in WIDTHS), "normal"),
    }
    return ref


def draft_axes(path):
    try:
        tags = ET.parse(path).getroot().get("data-logo-tags") or ""
    except ET.ParseError:
        return None
    kv = dict(t.split(":", 1) for t in tags.split(";") if ":" in t)
    return {a: kv.get(a, "none") for a in AXES} if kv else None


def main():
    args = sys.argv[1:]
    if not args or not os.path.isfile(args[0]):
        print(__doc__)
        sys.exit(2)
    text = open(args[0], encoding="utf-8").read()
    fails, warns = [], []
    body = section(text, "참고") or text  # no '## 참고' heading: read every list item as a reference
    refs = [parse_ref(ln) for ln in body.splitlines() if ln.strip().startswith("- ")]
    if len(refs) < 3:
        fails.append(f"{len(refs)} reference(s); collect at least 3 on the same axes")
    for r in refs:
        if not r["url"]:
            fails.append(f"reference '{r['name']}' has no URL")
        if r["missing"]:
            fails.append(f"reference '{r['name']}' is missing {', '.join(r['missing'])}")
    if re.search(r"!\[[^\]]*\]\(|<img\b|<svg\b", text):
        fails.append("image embedded in the board: link to references, do not copy their logos")
    differ = {}
    for ln in section(text, "다르게 할 축").splitlines():
        m = re.match(r"\s*-\s*(\w+)\s*:\s*(.+)", ln)
        if m:
            differ[m.group(1).lower()] = m.group(2).strip()
    if not differ:
        fails.append("no '다르게 할 축' line: say which axis the new mark differs on and why")
    for axis in differ:
        if axis not in AXES:
            fails.append(f"differ-on axis '{axis}' is not one of {', '.join(AXES)}")
    common = {a: Counter(r["axes"][a] for r in refs).most_common(1)[0] for a in AXES} if refs else {}
    if common:
        print("references: " + "  ".join(f"{a} {v} ({n}/{len(refs)})" for a, (v, n) in common.items()))

    files = []
    for t in args[1:]:
        files += sorted(os.path.join(t, f) for f in os.listdir(t) if f.endswith(".svg")) if os.path.isdir(t) else [t]
    for f in files:
        d = draft_axes(f)
        if not d:
            warns.append(f"{f}: no data-logo-tags (make drafts with logo_gen.py)")
            continue
        print(f"draft {os.path.basename(f)}: " + "  ".join(f"{a} {d[a]}" for a in AXES))
        for axis in differ:
            if axis in common and d.get(axis) == common[axis][0]:
                fails.append(f"{os.path.basename(f)} claims to differ on {axis} but is '{d[axis]}' like "
                             f"{common[axis][1]}/{len(refs)} references")
        for r in refs:
            if all(d[a] == r["axes"][a] for a in ("shape", "letter", "color")):
                fails.append(f"{os.path.basename(f)} has the same shape, letter and color as '{r['name']}'")
        if common and all(d[a] == common[a][0] for a in AXES):
            warns.append(f"{os.path.basename(f)} takes the most common value on every axis (blends in)")
    for m in fails:
        print(f"  FAIL {m}")
    for m in warns:
        print(f"  WARN {m}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)  "
          f"references {len(refs)}  drafts {len(files)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
