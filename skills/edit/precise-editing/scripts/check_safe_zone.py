#!/usr/bin/env python3
"""Check that subtitles stay out of the areas a shorts player covers with its own UI.

Usage:
  python check_safe_zone.py <subs.ass>  [--top 0.12] [--bottom 0.22] [--right 0.14] [--right-from 0.35]
  python check_safe_zone.py <subs.srt>  --res 1080x1920 --font-size 64 [--margin-v 120] [--align 2]

Vertical players (YouTube Shorts, TikTok, Reels) draw the title, caption, progress bar and
account row along the bottom, a header along the top, and a column of buttons on the right.
The zones are fractions of the frame and are *variables*: the defaults are a conservative
union, not a platform spec. Measure the current app and pass new values when they change.
  --top         covered band from the top edge (fraction of height)
  --bottom      covered band from the bottom edge (fraction of height)
  --right       covered column width from the right edge (fraction of width)
  --right-from  the button column starts this far down (fraction of height) and runs to the bottom band

.ass: reads PlayResX/Y, each style's Fontsize/Alignment/margins, and per-line {\\an} {\\pos}.
.srt: has no position, so the burn-in style is given on the command line (libass/ffmpeg default
is bottom-centre, --align 2). The text box is estimated from line count, font size and characters
(Hangul/CJK ≈ 1.0 em wide, other ≈ 0.55 em), so treat a near miss as a reason to look at a frame.
Exit 0 = every cue clear, 1 = a cue enters a covered zone.
"""
import re
import sys
import unicodedata

TAG = re.compile(r"\{[^}]*\}")


def opt(args, name, default, cast=float):
    if name in args:
        i = args.index(name)
        v = cast(args[i + 1])
        del args[i:i + 2]
        return v
    return default


def text_width(line, size):
    em = 0.0
    for ch in line:
        wide = unicodedata.east_asian_width(ch) in ("W", "F")
        em += 1.0 if wide else 0.55
    return em * size


def box(lines, size, align, ml, mr, mv, resx, resy, pos=None):
    """Return (x0, y0, x1, y1) of the text block, numpad alignment like ASS."""
    w = max((text_width(l, size) for l in lines), default=0)
    h = len(lines) * size * 1.2
    col, row = (align - 1) % 3, (align - 1) // 3  # col 0 left, 1 centre, 2 right; row 0 bottom, 1 middle, 2 top
    if pos:
        ax, ay = pos
    else:
        ax = [ml, resx / 2, resx - mr][col]
        ay = [resy - mv, resy / 2, mv][row]
    x0 = [ax, ax - w / 2, ax - w][col]
    y0 = [ay - h, ay - h / 2, ay][row]
    return x0, y0, x0 + w, y0 + h


def zones(resx, resy, z):
    return {
        "top UI": (0, 0, resx, resy * z["top"]),
        "bottom UI": (0, resy * (1 - z["bottom"]), resx, resy),
        "right buttons": (resx * (1 - z["right"]), resy * z["right_from"], resx, resy),
    }


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def parse_ass(path):
    text = open(path, encoding="utf-8-sig").read()
    resx = float(re.search(r"^PlayResX:\s*(\d+)", text, re.M).group(1)) if "PlayResX" in text else 384
    resy = float(re.search(r"^PlayResY:\s*(\d+)", text, re.M).group(1)) if "PlayResY" in text else 288
    styles, cues, sfmt, efmt = {}, [], None, None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("Format:"):
            fields = [f.strip() for f in line[7:].split(",")]
            if "Fontsize" in fields:
                sfmt = fields
            elif "Text" in fields:
                efmt = fields
        elif line.startswith("Style:") and sfmt:
            vals = [v.strip() for v in line[6:].split(",", len(sfmt) - 1)]
            s = dict(zip(sfmt, vals))
            styles[s["Name"]] = s
        elif line.startswith("Dialogue:") and efmt:
            vals = [v.strip() for v in line[9:].split(",", len(efmt) - 1)]
            cues.append(dict(zip(efmt, vals)))
    return resx, resy, styles, cues


def ass_boxes(path):
    resx, resy, styles, cues = parse_ass(path)
    out = []
    for n, c in enumerate(cues, 1):
        st = styles.get(c.get("Style", "Default"), next(iter(styles.values()), {}))
        size = float(st.get("Fontsize", 20))
        align = int(st.get("Alignment", 2))
        ml, mr, mv = (float(c.get(k, 0)) or float(st.get(k, 10)) for k in ("MarginL", "MarginR", "MarginV"))
        raw = c.get("Text", "")
        an = re.search(r"\\an(\d)", raw)
        align = int(an.group(1)) if an else align
        fs = re.search(r"\\fs(\d+(?:\.\d+)?)", raw)
        size = float(fs.group(1)) if fs else size
        p = re.search(r"\\pos\(\s*([\d.]+)\s*,\s*([\d.]+)\s*\)", raw)
        pos = (float(p.group(1)), float(p.group(2))) if p else None
        lines = [l for l in TAG.sub("", raw).replace("\\N", "\n").replace("\\n", "\n").split("\n") if l.strip()]
        out.append((n, c.get("Start", "?"), lines, box(lines, size, align, ml, mr, mv, resx, resy, pos)))
    return resx, resy, out


def srt_boxes(path, args):
    res = opt(args, "--res", "1080x1920", str)
    resx, resy = (float(v) for v in res.lower().split("x"))
    size = opt(args, "--font-size", 0)
    if not size:
        print("srt needs --font-size (px at --res) because .srt carries no style"); sys.exit(2)
    mv, align = opt(args, "--margin-v", resy * 0.05), int(opt(args, "--align", 2))
    ml = mr = opt(args, "--margin-h", resx * 0.05)
    out = []
    for n, b in enumerate(re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip()), 1):
        rows = b.strip().splitlines()
        k = next((i for i, l in enumerate(rows) if "-->" in l), None)
        if k is None:
            continue
        lines = [re.sub(r"<[^>]+>", "", l) for l in rows[k + 1:] if l.strip()]
        out.append((n, rows[k].split("-->")[0].strip(), lines, box(lines, size, align, ml, mr, mv, resx, resy)))
    return resx, resy, out


def main():
    args = sys.argv[1:]
    z = {"top": opt(args, "--top", 0.12), "bottom": opt(args, "--bottom", 0.22),
         "right": opt(args, "--right", 0.14), "right_from": opt(args, "--right-from", 0.35)}
    if not args:
        print(__doc__); sys.exit(2)
    path = args.pop(0)
    resx, resy, cues = ass_boxes(path) if path.lower().endswith(".ass") else srt_boxes(path, args)
    zs = zones(resx, resy, z)
    print(f"frame {resx:.0f}x{resy:.0f}; covered: top {z['top']:.0%}, bottom {z['bottom']:.0%}, "
          f"right {z['right']:.0%} from {z['right_from']:.0%} down")
    bad = 0
    for n, start, lines, b in cues:
        hit = [name for name, zb in zs.items() if overlap(b, zb)]
        if b[0] < 0 or b[2] > resx:
            hit.append("off-frame width")
        if hit:
            bad += 1
            print(f"[FAIL] #{n} {start}  y {b[1]:.0f}–{b[3]:.0f}, x {b[0]:.0f}–{b[2]:.0f}  under {', '.join(hit)}: "
                  f"{' / '.join(lines)[:30]}")
    print(f"cues: {len(cues)}, covered: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
