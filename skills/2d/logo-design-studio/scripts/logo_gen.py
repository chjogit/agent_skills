#!/usr/bin/env python3
"""Generate parametric SVG logo drafts. Standard library only (fontTools optional, for --font).

Usage:
  python logo_gen.py --brand "KIRI" --mode negative_space [--out logo.svg] [--font Bold.ttf]
                     [--primary #0F172A] [--accent #2563EB] [--light #93C5FD] [--no-wordmark] [--seed text]
                     [--on-dark]   reversed version for dark backgrounds (primary #F8FAFC, accent #60A5FA)
  python logo_gen.py --brand "KIRI" --all --out-dir drafts/      one file per mode
  python logo_gen.py --brand "KIRI" --mode primitive --shape hexagon      one primitive with the initial cut out
Wordmark style (the type axes of reference galleries such as logggos.club):
  --case upper|lower|title (default upper)   --width condensed|normal|extended (default normal)   --italic
  Serif, slab, script or a custom face come from the font file you pass with --font.
Modes (technique each one applies):
  golden_ratio      circles in 1 : 1/φ : 1/φ² (golden ratio, overlapping, negative space by mask)
  isometric         cube on a 30° grid with a cut top (isometric projection, grid system, negative space)
  negative_space    rounded tile with the initial cut out (negative space, geometric simplification)
  monoline_monogram one stroke width for frame and initials (monoline, monogram, grid system)
  generative        six seeded nodes from the brand name (dynamic identity, overlapping)
  primitive         one shape from --shape (circle square triangle pentagon hexagon star arrow wave)
                    with the initial cut out (geometric simplification, negative space)
Each file carries its reference tags in data-logo-tags (shape, letter, case, width, italic, color) so
logo_check.py prints them and board_check.py can compare drafts with a reference board.
Output rules: transparent background, cutouts are real <mask>s (works on any background),
viewBox only (scales), no raster. With --font the initials and wordmark are converted to paths, so
the logo looks the same on every computer; without it they stay <text> and logo_check.py warns.
Prints the file path and the techniques used. Exit 0 = written, 2 = usage.
"""
import hashlib
import math
import os
import sys

PHI = (1 + math.sqrt(5)) / 2
VIEW = 400
MARK_CY = 165
MODES = ("golden_ratio", "isometric", "negative_space", "monoline_monogram", "generative", "primitive")
SHAPES = ("circle", "square", "triangle", "pentagon", "hexagon", "star", "arrow", "wave")
MODE_SHAPE = {"golden_ratio": "circle", "isometric": "cube", "negative_space": "square",
              "monoline_monogram": "hexagon", "generative": "circle"}
WIDTH = {"condensed": (0.78, 1.0), "normal": (1.0, 6.0), "extended": (1.22, 14.0)}  # x scale, tracking px
TECHNIQUES = {
    "golden_ratio": "golden ratio, overlapping, negative space (mask)",
    "isometric": "isometric projection, grid system, negative space (mask)",
    "negative_space": "negative space (mask), geometric simplification",
    "monoline_monogram": "monoline, monogram, grid system",
    "generative": "dynamic/generative identity, overlapping",
    "primitive": "geometric simplification, negative space (mask)",
}


class Glyphs:
    """Text → SVG path data with fontTools, or None to keep <text>."""

    def __init__(self, font_path):
        self.font = None
        if not font_path:
            return
        from fontTools.ttLib import TTCollection, TTFont  # optional dependency
        self.font = TTCollection(font_path).fonts[0] if font_path.lower().endswith(".ttc") else TTFont(font_path)
        self.upm = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        self.gs = self.font.getGlyphSet()

    def path(self, text, cx, baseline, size, tracking=0.0):
        """Centered path for text at font size `size`, letter-spacing `tracking` (in px)."""
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        scale = size / self.upm
        names = [self.cmap.get(ord(ch)) for ch in text]
        widths = [self.gs[n].width * scale if n else size * 0.5 for n in names]
        total = sum(widths) + tracking * (len(text) - 1)
        x = cx - total / 2
        out = []
        for name, w in zip(names, widths):
            if name:
                pen = SVGPathPen(self.gs)
                self.gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
                out.append(pen.getCommands())
            x += w + tracking
        return " ".join(out)


def text_el(glyphs, text, cx, baseline, size, fill, weight=800, tracking=0.0):
    if glyphs.font:
        return f'<path d="{glyphs.path(text, cx, baseline, size, tracking)}" fill="{fill}"/>'
    return (f'<text x="{cx}" y="{baseline}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" letter-spacing="{tracking}" fill="{fill}">{text}</text>')


def golden_ratio(c, g, initials):
    r1 = 82.0
    r2, r3 = r1 / PHI, r1 / PHI / PHI
    cx = 200.0
    defs = (f'<mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{VIEW}" height="{VIEW}">'
            f'<rect width="{VIEW}" height="{VIEW}" fill="#fff"/>'
            f'<circle cx="{cx + r1 - r2 - (r2 - r3):.2f}" cy="{MARK_CY}" r="{r3:.2f}" fill="#000"/></mask>')
    body = (f'<g mask="url(#cut)"><circle cx="{cx}" cy="{MARK_CY}" r="{r1 - 9:.2f}" fill="none" '
            f'stroke="{c["primary"]}" stroke-width="18"/>'
            f'<circle cx="{cx + r1 - r2:.2f}" cy="{MARK_CY}" r="{r2:.2f}" fill="{c["accent"]}"/></g>')
    return defs, body


def isometric(c, g, initials):
    cx, cy, s = 200.0, MARK_CY, 78.0
    dx, dy = s * math.cos(math.radians(30)), s * math.sin(math.radians(30))
    top = f"{cx},{cy - s} {cx + dx:.2f},{cy - dy:.2f} {cx},{cy} {cx - dx:.2f},{cy - dy:.2f}"
    left = f"{cx - dx:.2f},{cy - dy:.2f} {cx},{cy} {cx},{cy + s} {cx - dx:.2f},{cy + dy:.2f}"
    right = f"{cx + dx:.2f},{cy - dy:.2f} {cx + dx:.2f},{cy + dy:.2f} {cx},{cy + s} {cx},{cy}"
    k = 0.38
    hole = (f"{cx},{cy - s + s * k} {cx + dx * (1 - k):.2f},{cy - dy:.2f} "
            f"{cx},{cy - s * k} {cx - dx * (1 - k):.2f},{cy - dy:.2f}")
    defs = (f'<mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{VIEW}" height="{VIEW}">'
            f'<rect width="{VIEW}" height="{VIEW}" fill="#fff"/><polygon points="{hole}" fill="#000"/></mask>')
    body = (f'<g mask="url(#cut)"><polygon points="{top}" fill="{c["light"]}"/>'
            f'<polygon points="{left}" fill="{c["primary"]}"/><polygon points="{right}" fill="{c["accent"]}"/></g>')
    return defs, body


def negative_space(c, g, initials):
    letter = initials[:1]
    cut = text_el(g, letter, 200, MARK_CY + 40, 120, "#000", 900)
    defs = (f'<mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{VIEW}" height="{VIEW}">'
            f'<rect width="{VIEW}" height="{VIEW}" fill="#fff"/>{cut}</mask>')
    body = (f'<rect x="118" y="{MARK_CY - 82}" width="164" height="164" rx="30" fill="{c["primary"]}" mask="url(#cut)"/>'
            f'<circle cx="270" cy="{MARK_CY - 70}" r="18" fill="{c["accent"]}"/>')
    return defs, body


def monoline_monogram(c, g, initials, stroke=17):
    pts = " ".join(f"{200 + 84 * math.cos(math.radians(a)):.2f},{MARK_CY + 84 * math.sin(math.radians(a)):.2f}"
                   for a in range(-90, 270, 60))
    body = (f'<polygon points="{pts}" fill="none" stroke="{c["primary"]}" stroke-width="{stroke}" '
            f'stroke-linejoin="round"/>' + text_el(g, initials[:2], 200, MARK_CY + 24, 68, c["primary"], 700, 4))
    return "", body


def generative(c, g, initials, seed):
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    nodes = []
    for i in range(6):
        ang = math.radians(i * 60 + digest[i] % 20 - 10)
        dist = 38 + digest[i + 6] % 30
        r = 18 + digest[i + 12] % 12
        color = c["primary"] if i % 2 == 0 else c["accent"]
        nodes.append(f'<circle cx="{200 + dist * math.cos(ang):.2f}" cy="{MARK_CY + dist * math.sin(ang):.2f}" '
                     f'r="{r}" fill="{color}"/>')
    return "", "".join(nodes)


def shape_points(shape, cx, cy, r):
    """Outline of one primitive as an SVG element string (fill set by the caller)."""
    def ring(n, rot=-90, radius=r):
        return " ".join(f"{cx + radius * math.cos(math.radians(rot + i * 360 / n)):.2f},"
                        f"{cy + radius * math.sin(math.radians(rot + i * 360 / n)):.2f}" for i in range(n))
    if shape == "circle":
        return f'<circle cx="{cx}" cy="{cy}" r="{r}"'
    if shape == "square":
        return f'<rect x="{cx - r * 0.89:.2f}" y="{cy - r * 0.89:.2f}" width="{r * 1.78:.2f}" height="{r * 1.78:.2f}" rx="{r * 0.12:.2f}"'
    if shape in ("triangle", "pentagon", "hexagon"):
        n = {"triangle": 3, "pentagon": 5, "hexagon": 6}[shape]
        return f'<polygon points="{ring(n, radius=r * (1.12 if n == 3 else 1.0))}" stroke-linejoin="round"'
    if shape == "star":
        pts = []
        for i in range(10):
            rad = r * 1.08 if i % 2 == 0 else r * 0.72
            a = math.radians(-90 + i * 36)
            pts.append(f"{cx + rad * math.cos(a):.2f},{cy + rad * math.sin(a):.2f}")
        return f'<polygon points="{" ".join(pts)}"'
    if shape == "arrow":
        w, h = r * 2.0, r * 1.7
        x0, y0 = cx - w / 2, cy - h / 2
        pts = [(0, .34), (.42, .34), (.42, 0), (1, .5), (.42, 1), (.42, .66), (0, .66)]
        return '<polygon points="' + " ".join(f"{x0 + px * w:.2f},{y0 + py * h:.2f}" for px, py in pts) + '"'
    # wave: a rounded tile whose top edge is one sine period
    w, top, bot = r * 1.8, cy - r * 0.55, cy + r * 0.85
    x0 = cx - w / 2
    d = f"M{x0:.2f},{top:.2f} C{x0 + w * .25:.2f},{top - r * .5:.2f} {x0 + w * .25:.2f},{top + r * .5:.2f} " \
        f"{cx:.2f},{top:.2f} S{x0 + w * .75:.2f},{top - r * .5:.2f} {x0 + w:.2f},{top:.2f} " \
        f"L{x0 + w:.2f},{bot:.2f} L{x0:.2f},{bot:.2f} Z"
    return f'<path d="{d}"'


def primitive(c, g, initials, shape="hexagon"):
    letter = initials[:1]
    size = {"triangle": 74, "star": 62, "arrow": 66}.get(shape, 100)
    ly = MARK_CY + size * 0.36 + {"triangle": 14, "wave": 14, "star": 6}.get(shape, 0)
    lx = 200 + (24 if shape == "arrow" else 0)  # arrow: the letter sits in the head, not across the shaft
    cut = text_el(g, letter, lx, ly, size, "#000", 900)
    defs = (f'<mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{VIEW}" height="{VIEW}">'
            f'<rect width="{VIEW}" height="{VIEW}" fill="#fff"/>{cut}</mask>')
    return defs, shape_points(shape, 200, MARK_CY, 84) + f' fill="{c["accent"]}" mask="url(#cut)"/>'


def hue_name(hexcolor):
    """The colour family a gallery would file this colour under (logggos.club colour filter + neutrals)."""
    h = hexcolor.lstrip("#")
    h = "".join(ch * 2 for ch in h) if len(h) == 3 else h
    r, g_, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g_, b), min(r, g_, b)
    light, sat = (mx + mn) / 2, (mx - mn)
    if sat < 0.12:
        return "black" if light < 0.2 else "white" if light > 0.92 else "gray"
    hue = (60 * ((g_ - b) / sat % 6) if mx == r else 60 * ((b - r) / sat + 2) if mx == g_ else 60 * ((r - g_) / sat + 4))
    if (hue < 45 or hue >= 345) and light < 0.4 and mx < 0.7:
        return "brown" if hue >= 15 else "red"
    for edge, name in ((15, "red"), (45, "orange"), (70, "yellow"), (165, "green"), (255, "blue"), (290, "purple"),
                       (345, "pink"), (360, "red")):
        if hue < edge:
            return name
    return "red"


def styled_word(glyphs, brand, colors, case, width, italic):
    text = {"upper": brand.upper(), "lower": brand.lower(), "title": brand.title()}[case]
    sx, tracking = WIDTH[width]
    el = text_el(glyphs, text, 200, 322, 34, colors["primary"], 800, tracking)
    tf = []
    if sx != 1.0:
        tf.append(f"translate(200 0) scale({sx} 1) translate(-200 0)")
    if italic:
        tf.append("translate(0 322) skewX(-10) translate(0 -322)")
    return f'<g transform="{" ".join(tf)}">{el}</g>' if tf else el


def build(brand, mode, colors, glyphs, wordmark=True, seed=None, shape="hexagon", case="upper", width="normal",
          italic=False):
    words = brand.split()
    initials = ("".join(w[0] for w in words[:2]) if len(words) > 1 else brand[:2]).upper()
    fn = {"golden_ratio": golden_ratio, "isometric": isometric, "negative_space": negative_space,
          "monoline_monogram": monoline_monogram}.get(mode)
    if mode == "primitive":
        defs, body = primitive(colors, glyphs, initials, shape)
    else:
        defs, body = fn(colors, glyphs, initials) if fn else generative(colors, glyphs, initials, seed or brand)
    height = VIEW if wordmark else 290
    word = styled_word(glyphs, brand, colors, case, width, italic) if wordmark else ""
    tags = [f"shape:{shape if mode == 'primitive' else MODE_SHAPE[mode]}", f"letter:{initials[:1]}",
            f"color:{hue_name(colors['accent'])}"]
    if wordmark:
        tags += [f"case:{case}", f"width:{width}"] + (["italic"] if italic else []) + \
                ([f"words:{len(words)}"] if len(words) > 1 else [])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW} {height}" role="img" '
            f'aria-label="{brand} logo" data-logo-tags="{";".join(tags)}">\n<title>{brand}</title>\n'
            + (f"<defs>{defs}</defs>\n" if defs else "") + f"{body}\n{word}\n</svg>\n")


def opt(args, name, default=None):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


def flag(args, name):
    if name in args:
        args.remove(name)
        return True
    return False


def main():
    args = sys.argv[1:]
    brand = opt(args, "--brand")
    mode, out, out_dir = opt(args, "--mode", "negative_space"), opt(args, "--out", "logo.svg"), opt(args, "--out-dir")
    dark = flag(args, "--on-dark")
    colors = {"primary": opt(args, "--primary", "#F8FAFC" if dark else "#0F172A"),
              "accent": opt(args, "--accent", "#60A5FA" if dark else "#2563EB"),
              "light": opt(args, "--light", "#DBEAFE" if dark else "#93C5FD")}
    font, seed = opt(args, "--font"), opt(args, "--seed")
    every, wordmark = flag(args, "--all"), not flag(args, "--no-wordmark")
    shape, case, width = opt(args, "--shape", "hexagon"), opt(args, "--case", "upper"), opt(args, "--width", "normal")
    italic = flag(args, "--italic")
    if not brand or args or (mode not in MODES and not every) or shape not in SHAPES \
            or case not in ("upper", "lower", "title") or width not in WIDTH:
        print(__doc__)
        sys.exit(2)
    glyphs = Glyphs(font)
    jobs = [(m, os.path.join(out_dir or ".", f"logo_{m}.svg")) for m in MODES] if every else [(mode, out)]
    for m, path in jobs:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        svg = build(brand, m, colors, glyphs, wordmark, seed, shape, case, width, italic)
        open(path, "w", encoding="utf-8").write(svg)
        tags = svg.split('data-logo-tags="', 1)[1].split('"', 1)[0]
        print(f"{path}  [{m}] {TECHNIQUES[m]}  tags {tags}"
              f"{'' if glyphs.font else '  (text not outlined: pass --font)'}")


if __name__ == "__main__":
    main()
