#!/usr/bin/env python3
"""Static motion / canvas lint for a page (HTML with inline or linked CSS/JS, or a folder of .html/.css/.js).

Usage: python motion_lint.py <index.html | folder> [...]
FAIL
  layout-anim      transition/animation/@keyframes on width, height, top, left, right, bottom, margin, padding
  transition-all   transition: all
  reduced-motion   no prefers-reduced-motion handling (CSS media query or matchMedia)
  motion-scale     no --motion-scale token, or literal ms/s durations that bypass it
  frame-reads      getComputedStyle / getBoundingClientRect / offsetWidth... inside a requestAnimationFrame callback
  canvas-a11y      background <canvas> without aria-hidden="true" or without pointer-events: none
  canvas-dpr       canvas sized without devicePixelRatio (blurry on high-DPI screens)
  interval-anim    setInterval driving animation (use requestAnimationFrame)
WARN
  scroll-reads     layout reads inside a scroll handler, or a scroll listener without { passive: true }
  dpr-cap          devicePixelRatio used without a cap (Math.min(devicePixelRatio, 2))
  hidden-pause     rAF loop without document.hidden / visibilitychange pause
  resize           canvas never re-measured on resize
  motion-control   no visible motion control (buttons with data-motion-option, or a labelled control)
  3d-toggle        canvas background without a 3D on/off control (data-3d-toggle)
  telemetry        no window.__motion telemetry (motion_probe.py can check less without it)
  webgl-lib        three.js / babylon imported for a background (Canvas 2D is usually enough)
Exit 0 = no FAIL, 1 = FAIL.
"""
import os, re, sys

LAYOUT = r"(?:width|height|top|left|right|bottom|margin(?:-\w+)?|padding(?:-\w+)?|inset)"
READS = r"getComputedStyle|getBoundingClientRect|offset(?:Width|Height|Top|Left)|client(?:Width|Height)|scroll(?:Width|Height)\b"


def gather(path):
    """Return {'css': text, 'js': text, 'html': text, 'files': [...]} with inline and linked sources."""
    out = {"css": "", "js": "", "html": "", "files": []}
    paths = []
    if os.path.isdir(path):
        for d, dns, fns in os.walk(path):
            dns[:] = [x for x in dns if x not in ("node_modules", ".git", "dist", "build")]
            paths += [os.path.join(d, f) for f in fns if f.endswith((".html", ".css", ".js", ".mjs", ".ts"))]
    else:
        paths = [path]
    for p in paths:
        text = open(p, encoding="utf-8", errors="ignore").read()
        out["files"].append(p)
        if p.endswith(".html"):
            out["html"] += text
            out["css"] += "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", text, re.S | re.I))
            out["js"] += "\n".join(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", text, re.S | re.I))
            base = os.path.dirname(p)
            for href in re.findall(r'<link[^>]+href="([^"]+\.css)"', text) + re.findall(r'<script[^>]+src="([^"]+\.m?js)"', text):
                lp = os.path.join(base, href)
                if os.path.isfile(lp) and lp not in paths:
                    (out.__setitem__("css", out["css"] + open(lp, encoding="utf-8").read()) if lp.endswith(".css")
                     else out.__setitem__("js", out["js"] + open(lp, encoding="utf-8").read()))
        elif p.endswith(".css"):
            out["css"] += text
        else:
            out["js"] += text
    return out


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def function_bodies(js, name):
    """Bodies of `function name(...) {...}` and `const name = (...) => {...}` (brace matched)."""
    bodies = []
    for m in re.finditer(rf"(?:function\s+{re.escape(name)}\s*\([^)]*\)|(?:const|let|var)\s+{re.escape(name)}\s*=\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>)\s*{{", js):
        i, depth = m.end(), 1
        while i < len(js) and depth:
            depth += {"{": 1, "}": -1}.get(js[i], 0)
            i += 1
        bodies.append(js[m.end():i])
    return bodies


def calls_in(js, body, seen, depth=0):
    """Body plus the bodies of plain functions it calls (two levels), to see what a frame really does."""
    text = body
    if depth >= 2:
        return text
    for name in set(re.findall(r"\b([A-Za-z_]\w*)\s*\(", body)) - seen:
        if name in ("if", "for", "while", "switch", "return", "function", "requestAnimationFrame"):
            continue
        seen.add(name)
        for b in function_bodies(js, name):
            text += "\n" + calls_in(js, b, seen, depth + 1)
    return text


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    fails, warns = [], []
    for target in sys.argv[1:]:
        src = gather(target)
        css, js, html = strip_comments(src["css"]), src["js"], src["html"]
        name = os.path.relpath(target)
        F = lambda rule, msg: fails.append(f"{name}: {rule}: {msg}")
        W = lambda rule, msg: warns.append(f"{name}: {rule}: {msg}")

        # --- CSS motion ---
        for m in re.finditer(r"transition(?:-property)?\s*:\s*([^;}]+)", css):
            v = m.group(1)
            if re.search(r"\ball\b", v):
                F("transition-all", f"'{v.strip()[:60]}' animates every property; name transform/opacity")
            if re.search(rf"(?<![\w-]){LAYOUT}(?![\w-])", v.split("var(")[0]):
                F("layout-anim", f"transition on a layout property: '{v.strip()[:60]}'")
        for kf in re.finditer(r"@keyframes\s+([\w-]+)\s*{(.*?)}\s*}", css, re.S):
            if re.search(rf"(?<![\w-]){LAYOUT}\s*:", kf.group(2)):
                F("layout-anim", f"@keyframes {kf.group(1)} changes a layout property; use transform")
        if re.search(r"\.style\.(left|top|width|height|marginLeft|marginTop)\s*=", js) or \
           re.search(r"\.style\.setProperty\(\s*['\"](left|top|width|height|margin-left|margin-top)['\"]", js) or \
           re.search(r"\.animate\(\s*\[[^\]]*\b(left|top|width|height)\s*:", js):
            F("layout-anim", "JS writes left/top/width/height every frame; write transform instead")

        if not re.search(r"prefers-reduced-motion", css + js):
            F("reduced-motion", "no prefers-reduced-motion handling (CSS @media or matchMedia)")

        if "--motion-scale" not in css + js:
            F("motion-scale", "no --motion-scale token: durations cannot be slowed for inspection or turned off")
        else:
            lit = []
            for m in re.finditer(r"(transition(?:-duration|-delay)?|animation(?:-duration|-delay)?)\s*:\s*([^;}]+)", css):
                for d in re.findall(r"(?<![\w.(*-])(\d*\.?\d+m?s)\b", m.group(2)):
                    if not re.fullmatch(r"0m?s", d):
                        lit.append(f"{m.group(1)}: {d}")
            for m in re.finditer(r"duration\s*:\s*(\d{2,})", js):
                if "motionScale" not in js[max(0, m.start() - 200):m.end() + 40]:
                    lit.append(f"JS duration {m.group(1)}")
            if lit:
                F("motion-scale", f"{len(lit)} duration(s) bypass --motion-scale, e.g. {lit[0]}; use calc(<ms> * var(--motion-scale)) or a --dur-* token")

        # --- JS frame loop ---
        raf_targets = set(re.findall(r"requestAnimationFrame\(\s*([A-Za-z_]\w*)\s*\)", js))
        frame_text = ""
        for t in raf_targets:
            for b in function_bodies(js, t):
                frame_text += calls_in(js, b, {t})
        for m in re.finditer(r"requestAnimationFrame\(\s*(?:\([^)]*\)|\w+)\s*=>\s*{", js):
            i, depth = m.end(), 1
            while i < len(js) and depth:
                depth += {"{": 1, "}": -1}.get(js[i], 0); i += 1
            frame_text += js[m.end():i]
        if frame_text:
            r = re.findall(READS, frame_text)
            if r:
                F("frame-reads", f"{sorted(set(r))} inside the animation frame: read layout/styles once (resize, theme change) and cache")
            if not re.search(r"document\.hidden|visibilitychange", js):
                W("hidden-pause", "rAF loop never pauses when the tab is hidden")
        if re.search(r"setInterval\([^)]*\)", js) and re.search(r"\.style\.|ctx\.|\.animate\(", js) and not raf_targets:
            F("interval-anim", "setInterval drives animation; use requestAnimationFrame so frames sync with the display")

        for m in re.finditer(r"addEventListener\(\s*['\"]scroll['\"]\s*,(.{0,400}?)\)\s*;", js, re.S):
            handler = m.group(1)
            if "passive" not in handler:
                W("scroll-reads", "scroll listener without { passive: true }")
            if re.search(READS, handler):
                W("scroll-reads", "layout read inside the scroll handler; store scrollY and do the work in rAF")

        # --- canvas ---
        if re.search(r"<canvas", html, re.I):
            tag = re.search(r"<canvas[^>]*>", html, re.I).group(0)
            if 'aria-hidden="true"' not in tag:
                F("canvas-a11y", "background canvas needs aria-hidden=\"true\" (screen readers should skip decoration)")
            cid = re.search(r'id="([^"]+)"', tag)
            sel = rf"(#{re.escape(cid.group(1))}|canvas)" if cid else r"canvas"
            if not re.search(rf"{sel}[^{{]*{{[^}}]*pointer-events\s*:\s*none", css):
                F("canvas-a11y", "background canvas without pointer-events: none (it would swallow clicks)")
            if "devicePixelRatio" not in js:
                F("canvas-dpr", "canvas size ignores devicePixelRatio; lines blur on high-DPI screens")
            elif not re.search(r"Math\.min\([^)]*devicePixelRatio", js):
                W("dpr-cap", "cap devicePixelRatio (Math.min(devicePixelRatio, 2)); 3x screens cost 2.25x the pixels")
            if not re.search(r"addEventListener\(\s*['\"]resize|ResizeObserver", js):
                W("resize", "canvas is never re-measured on resize")
            if "data-3d-toggle" not in html:
                W("3d-toggle", "no 3D on/off control (data-3d-toggle) for low-power devices or preference")
        if not re.search(r"data-motion-option|aria-label=\"[^\"]*(모션|motion)", html, re.I):
            W("motion-control", "no visible motion control (1x / 0.5x / off)")
        if "__motion" not in js:
            W("telemetry", "no window.__motion telemetry")
        if re.search(r"from\s+['\"]three['\"]|three(\.module)?\.min\.js|babylon", html + js):
            W("webgl-lib", "WebGL library for a background: check a Canvas 2D projection would not do")

    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
