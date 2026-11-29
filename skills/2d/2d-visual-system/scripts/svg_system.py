#!/usr/bin/env python3
"""Check that a set of icons / illustrations speaks one visual language.

Usage: python svg_system.py <icons.svg | folder of .svg> [...] [--max-colors 2] [--allow-gradient] [--grid 0.5]
An icon is a top-level <g id="..."> or <symbol id="..."> in a sprite, or one .svg file in a folder.

FAIL
  mixed-style    some icons are filled shapes and others are outlines
  stroke-weight  more than one effective stroke width (stroke-width x transform scale, 0.25 tolerance)
  colors         more distinct colours than --max-colors (none / currentColor / transparent not counted)
  effects        gradients, filters, embedded raster <image> (decoration that breaks at small sizes), unless --allow-gradient
WARN
  caps-joins     stroke-linecap / stroke-linejoin differ between icons
  corner-radius  more than one rx value on rectangles
  off-grid       coordinates off the --grid step (default 0.5 unit) in more than 20% of numbers
  size           icon files with different viewBox sizes
  text           <text> inside an icon (fonts are not guaranteed; outline it or use a label)
Exit 0 = no FAIL, 1 = FAIL.
"""
import os, re, sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"
SHAPES = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}


def tag(e):
    return e.tag.replace(NS, "")


def style_map(e):
    st = {}
    for part in (e.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1); st[k.strip()] = v.strip()
    for k in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "rx"):
        if e.get(k) is not None:
            st.setdefault(k, e.get(k))
    return st


def scale_of(transform):
    s = 1.0
    for m in re.finditer(r"scale\(\s*([-\d.]+)(?:[ ,]+([-\d.]+))?\s*\)", transform or ""):
        s *= abs(float(m.group(1)))
    for m in re.finditer(r"matrix\(\s*([-\d.]+)[ ,]+([-\d.]+)", transform or ""):
        s *= (float(m.group(1)) ** 2 + float(m.group(2)) ** 2) ** 0.5
    return s


def walk(e, inherited, scale, out):
    st = {**inherited, **{k: v for k, v in style_map(e).items() if k != "rx"}}
    sc = scale * scale_of(e.get("transform"))
    if tag(e) in SHAPES:
        out.append((e, st, sc))
    for ch in e:
        walk(ch, st, sc, out)


def icons_in(path):
    """[(name, element, inherited_style, inherited_scale)]: <symbol id> or <g id> at any depth, else the whole file."""
    root = ET.parse(path).getroot()
    parent = {c: p for p in root.iter() for c in p}

    def inherited(e):
        chain, n = [], parent.get(e)
        while n is not None:
            chain.append(n); n = parent.get(n)
        st, sc = {}, 1.0
        for a in reversed(chain):
            st.update({k: v for k, v in style_map(a).items() if k != "rx"})
            sc *= scale_of(a.get("transform"))
        return st, sc

    picks = [e for e in root.iter() if tag(e) in ("symbol", "g") and e.get("id")]
    picks = [e for e in picks if not any(parent.get(x) is not None and x in picks for x in [parent.get(e)])]  # outermost ids only
    if not picks:
        return root, [(os.path.splitext(os.path.basename(path))[0], root, {}, 1.0)]
    return root, [(e.get("id"), e, *inherited(e)) for e in picks]


def main():
    args = sys.argv[1:]
    opt = {"--max-colors": 2, "--grid": 0.5}
    allow_grad = "--allow-gradient" in args
    args = [a for a in args if a != "--allow-gradient"]
    for k in opt:
        if k in args:
            i = args.index(k); opt[k] = float(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    files = []
    for a in args:
        files += sorted(os.path.join(a, f) for f in os.listdir(a) if f.endswith(".svg")) if os.path.isdir(a) else [a]
    icons, sizes, defs_effects = [], {}, []
    for f in files:
        root, found = icons_in(f)
        vb = root.get("viewBox")
        if vb and len(files) > 1:
            sizes[f] = tuple(vb.split()[2:])
        for t in ("linearGradient", "radialGradient", "filter", "image", "pattern"):
            if root.iter(NS + t) and any(True for _ in root.iter(NS + t)):
                defs_effects.append(f"{os.path.basename(f)}: <{t}>")
        for name, el, st0, sc0 in found:
            shapes = []
            walk(el, st0, sc0, shapes)
            texts = sum(1 for _ in el.iter(NS + "text"))
            icons.append({"name": name, "shapes": shapes, "texts": texts, "el": el})

    fails, warns = [], []
    print(f"{'icon':<14} {'kind':<8} {'stroke':<10} {'caps/joins':<16} colours")
    kinds, widths, capjoin, colours_all, radii = {}, {}, {}, set(), set()
    nums_total = nums_off = 0
    for ic in icons:
        k_fill = k_line = 0
        ws, cols, cj = set(), set(), set()
        for e, st, sc in ic["shapes"]:
            fill, stroke = st.get("fill", "black"), st.get("stroke", "none")
            if stroke not in ("none", "transparent"):
                k_line += 1
                ws.add(round(float(re.sub(r"[^\d.]", "", st.get("stroke-width", "1")) or 1) * sc, 2))
                cj.add(f"{st.get('stroke-linecap', 'butt')}/{st.get('stroke-linejoin', 'miter')}")
            if fill not in ("none", "transparent") and not (stroke not in ("none", "transparent") and fill == "#fff"):
                k_fill += 1
            for c in (fill, stroke):
                c = c.strip().lower()
                if c and c not in ("none", "transparent", "currentcolor", "inherit"):
                    cols.add(c)
            if tag(e) == "rect" and e.get("rx"):
                radii.add(e.get("rx"))
            for v in re.findall(r"-?\d*\.?\d+", " ".join(e.get(a, "") for a in ("d", "points", "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "width", "height"))):
                nums_total += 1
                if abs(float(v) / opt["--grid"] - round(float(v) / opt["--grid"])) > 1e-6:
                    nums_off += 1
        kind = "fill" if k_fill and not k_line else "outline" if k_line and not k_fill else "mixed" if k_fill and k_line else "empty"
        kinds[ic["name"]], widths[ic["name"]], capjoin[ic["name"]] = kind, ws, cj
        colours_all |= cols
        print(f"{str(ic['name'])[:14]:<14} {kind:<8} {','.join(str(w) for w in sorted(ws)) or '-':<10} {','.join(sorted(cj)) or '-':<16} {', '.join(sorted(cols)) or '-'}")
        if ic["texts"]:
            warns.append(f"text: '{ic['name']}' has <text>; outline it or use a real label")

    kset = {k for k in kinds.values() if k != "empty"}
    if len(kset) > 1:
        fails.append(f"mixed-style: {', '.join(f'{n}={k}' for n, k in kinds.items())}; choose outline or fill for the whole set")
    allw = sorted({w for ws in widths.values() for w in ws})
    if allw and allw[-1] - allw[0] > 0.25:
        fails.append(f"stroke-weight: effective stroke widths {allw}; use one weight for the set")
    if len(colours_all) > opt["--max-colors"]:
        fails.append(f"colors: {len(colours_all)} colours {sorted(colours_all)} (max {int(opt['--max-colors'])}); use currentColor and one accent")
    if defs_effects and not allow_grad:
        fails.append(f"effects: {', '.join(defs_effects)}; flat shapes stay legible at 16-24px")
    cjs = {c for v in capjoin.values() for c in v}
    if len(cjs) > 1:
        warns.append(f"caps-joins: {sorted(cjs)}")
    if len(radii) > 1:
        warns.append(f"corner-radius: rx values {sorted(radii)}")
    if nums_total and nums_off / nums_total > 0.2:
        warns.append(f"off-grid: {nums_off}/{nums_total} coordinates off the {opt['--grid']} grid")
    if len(set(sizes.values())) > 1:
        warns.append(f"size: viewBox sizes differ {sorted(set(sizes.values()))}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"icons: {len(icons)}  result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
