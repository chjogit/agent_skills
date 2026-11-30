#!/usr/bin/env python3
"""Check SVG logo files before delivery. Standard library only.

Usage: python logo_check.py <logo.svg | folder> [--bg #FFFFFF ...] [--favicon 24] [--max-colors 3] [--color blue]
Per file:
  FAIL  not valid XML, no viewBox, or an embedded raster <image>
  FAIL  a full-size background rect (logo is not transparent)
  FAIL  white-fill cutout: a #FFF shape drawn on top instead of a <mask> (breaks on dark backgrounds)
  FAIL  on a background given with --bg, the main color (most shapes) or every color is under 3:1
  WARN  <text> left in (looks different on computers without the font: outline with logo_gen --font)
  WARN  without --bg: reads on neither white nor #111111 (the 'reads_on' number says which one it suits;
        deliver one file per background: logo_gen --on-dark)
  WARN  opacity / gradient / filter (lost in 1-color print and stamping)
  WARN  more than --max-colors colors
  WARN  a stroke or circle thinner than 1px at --favicon size (disappears as a favicon)
  FAIL  --color NAME given and the brand color (most-used non-neutral color) files under another family
        (families as reference galleries filter them: red orange yellow green blue purple pink brown gray,
        plus black and white for a mark with no hue)
Also prints 'hue' (that family) and the logo_gen reference tags (data-logo-tags) when present.
Prints one line per file plus the numbers it judged by. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_gen import hue_name  # noqa: E402  (one colour-family rule for both scripts)

WHITE = {"#fff", "#ffffff", "white"}
COLOR = re.compile(r"^#(?:[0-9a-fA-F]{3}){1,2}$")


def tag(el):
    return el.tag.rsplit("}", 1)[-1]


def hexrgb(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(c):
    def lin(v):
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in hexrgb(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def num(v, default=0.0):
    try:
        return float(re.sub(r"[a-z%]+$", "", str(v)))
    except ValueError:
        return default


def visible(root):
    """Elements that paint, i.e. not inside <defs>/<mask>/<clipPath>."""
    out = []

    def walk(el, hidden):
        t = tag(el)
        hidden = hidden or t in ("defs", "mask", "clipPath", "title", "desc")
        if not hidden:
            out.append(el)
        for ch in el:
            walk(ch, hidden)
    walk(root, False)
    return out


def check(path, bgs, favicon, max_colors, want_color=None):
    fails, warns = [], []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [f"invalid XML: {e}"], [], {}
    vb = root.get("viewBox")
    if not vb:
        return ["no viewBox (will not scale)"], [], {}
    _, _, vw, vh = (num(x) for x in vb.replace(",", " ").split())
    scale = favicon / max(vw, vh)
    els = list(root.iter())
    if any(tag(e) == "image" for e in els):
        fails.append("embedded raster <image>")
    paint = visible(root)
    colors, thin, uses = set(), [], {}
    for e in paint:
        t = tag(e)
        if t == "rect" and num(e.get("width")) >= vw * 0.98 and num(e.get("height")) >= vh * 0.98 \
                and (e.get("fill") or "#000").lower() != "none":
            fails.append(f"background rect {e.get('fill')} (logo is not transparent)")
            continue
        fill, stroke = (e.get("fill") or "").lower(), (e.get("stroke") or "").lower()
        if fill in WHITE and t in ("circle", "rect", "polygon", "path", "ellipse") and not e.get("mask"):
            fails.append(f"white-fill cutout <{t}> (use a <mask>)")
            continue
        for c in (fill, stroke):
            if COLOR.match(c):
                colors.add(c)
                uses[c] = uses.get(c, 0) + 1
        if stroke and stroke != "none" and e.get("stroke-width"):
            thin.append(("stroke", num(e.get("stroke-width")) * scale))
        if t == "circle":
            thin.append(("circle r", num(e.get("r")) * scale))
        if any(e.get(a) not in (None, "1") for a in ("opacity", "fill-opacity", "stroke-opacity")):
            warns.append(f"opacity on <{t}> (lost in 1-color print)")
    if any(tag(e) in ("linearGradient", "radialGradient", "filter") for e in els):
        warns.append("gradient/filter (lost in 1-color print)")
    if any(tag(e) == "text" for e in els):
        warns.append("<text> not outlined (pass --font to logo_gen)")
    main = max(sorted(uses), key=uses.get) if uses else None

    def reads(bg):
        return bool(colors) and contrast(main, bg) >= 3 and any(contrast(c, bg) >= 3 for c in colors)
    for bg in bgs:
        if not reads(bg):
            low = sorted(c for c in colors if contrast(c, bg) < 3)
            fails.append(f"on {bg}: main color {main} or all colors under 3:1 ({', '.join(low)})")
    reads_on = [n for n, bg in (("white", "#FFFFFF"), ("dark", "#111111")) if reads(bg)]
    if not bgs and not reads_on:
        warns.append("reads on neither white nor #111111 (main color under 3:1 on both)")
    if len(colors) > max_colors:
        warns.append(f"{len(colors)} colors > {max_colors}")
    small = [f"{k} {v:.2f}px" for k, v in thin if 0 < v < 1]
    if small:
        warns.append(f"at {favicon}px: {', '.join(sorted(set(small)))} under 1px")
    seen = []
    warns = [w for w in warns if not (w in seen or seen.append(w))]
    hued = sorted((c for c in uses if hue_name(c) not in ("black", "white", "gray")), key=lambda c: (-uses[c], c))
    hue = hue_name(hued[0]) if hued else (hue_name(main) if main else "none")
    if want_color and hue != want_color:
        fails.append(f"brand color files under '{hue}', brief asks for '{want_color}'")
    stats = {"reads_on": "+".join(reads_on) or "none", "colors": len(colors), "hue": hue, "elements": len(els),
             "bytes": os.path.getsize(path)}
    if root.get("data-logo-tags"):
        stats["tags"] = root.get("data-logo-tags")
    return fails, warns, stats


def main():
    args = sys.argv[1:]
    bgs, favicon, max_colors, want = [], 24, 3, None
    if "--color" in args:
        i = args.index("--color")
        want = args[i + 1].lower()
        del args[i:i + 2]
    while "--bg" in args:
        i = args.index("--bg")
        bgs.append(args[i + 1])
        del args[i:i + 2]
    for name in ("--favicon", "--max-colors"):
        if name in args:
            i = args.index(name)
            val = int(args[i + 1])
            del args[i:i + 2]
            favicon, max_colors = (val, max_colors) if name == "--favicon" else (favicon, val)
    families = ("red", "orange", "yellow", "green", "blue", "purple", "pink", "brown", "gray", "black", "white")
    if len(args) != 1 or not os.path.exists(args[0]) or not all(COLOR.match(b) for b in bgs) \
            or (want and want not in families):
        print(__doc__)
        sys.exit(2)
    target = args[0]
    files = sorted(os.path.join(target, f) for f in os.listdir(target) if f.endswith(".svg")) \
        if os.path.isdir(target) else [target]
    bad = 0
    for f in files:
        fails, warns, stats = check(f, bgs, favicon, max_colors, want)
        state = "FAIL" if fails else ("WARN" if warns else "PASS")
        bad += bool(fails)
        nums = "  ".join(f"{k} {v}" for k, v in stats.items())
        print(f"[{state}] {f}  {nums}")
        for m in fails:
            print(f"  FAIL {m}")
        for m in warns:
            print(f"  WARN {m}")
    print(f"{len(files)} file(s), {bad} FAIL")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
