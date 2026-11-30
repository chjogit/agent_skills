#!/usr/bin/env python3
"""Check a single-file HTML/SVG diagram: self-contained, named, readable in light and dark.

Usage: python svg_check.py <diagram.html|.svg> [...] [--offline] [--grid 4]
Static (file text):
  external <script>/<link>/<img>/url()/@import          FAIL (web fonts only WARN; FAIL with --offline)
  animation without a prefers-reduced-motion rule        FAIL
  shadows (box-shadow, drop-shadow, feDropShadow)        WARN
Rendered (Chromium, light and dark colour scheme):
  every <svg> has role="img" and a name from <title>/aria-label   FAIL
  no <desc> / aria-describedby                           WARN
  text contrast against the shape behind it < 4.5:1      FAIL (per scheme)
  labels overlapping each other                          FAIL
  a label spilling out of the box it sits in             FAIL
  light and dark render the same background              WARN (no dark variant)
  more than 2 accent (chromatic) colours                 WARN
  geometry off the grid (x/y/width/height/r...) > 10%    WARN
Exit 0 = pass, 1 = fail.
"""
import os, re, sys

EXT = re.compile(r"""(?:<script[^>]+src|<link[^>]+href|<img[^>]+src|<image[^>]+href|@import\s+(?:url\()?|url\()\s*=?\s*["']?(https?:)?//([^"')\s>]+)""", re.I)
FONT_HOST = re.compile(r"^(fonts\.googleapis\.com|fonts\.gstatic\.com)")
ANIM = re.compile(r"@keyframes|animation\s*:|<animate|<animateTransform|<animateMotion|\.animate\(", re.I)
SHADOW = re.compile(r"box-shadow\s*:\s*(?!none)|drop-shadow\(|<feDropShadow", re.I)

JS = r"""
(grid) => {
  const rgb = s => { const m = (s||'').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const lum = c => { const f = v => { v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4); };
    return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b); };
  const ratio = (a,b) => { const x=lum(a), y=lum(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); };
  const over = (top, bot) => ({r: top.r*top.a+bot.r*(1-top.a), g: top.g*top.a+bot.g*(1-top.a), b: top.b*top.a+bot.b*(1-top.a), a:1});
  const pageBg = () => { for (const el of [document.body, document.documentElement]) { const c = rgb(getComputedStyle(el).backgroundColor); if (c && c.a>0) return c; } return {r:255,g:255,b:255,a:1}; };
  const sat = c => { const mx=Math.max(c.r,c.g,c.b), mn=Math.min(c.r,c.g,c.b); return mx===0?0:(mx-mn)/mx; };
  const out = {svgs: [], texts: [], overlaps: [], spills: [], low: [], accents: [], offgrid: 0, coords: 0, bg: getComputedStyle(document.body).backgroundColor};
  const bg0 = pageBg();
  const shapes = [...document.querySelectorAll('svg rect, svg circle, svg ellipse, svg polygon, svg path')];
  const accent = new Set();
  for (const s of document.querySelectorAll('svg')) {
    const t = s.querySelector(':scope > title');
    const lb = s.getAttribute('aria-labelledby'); const db = s.getAttribute('aria-describedby');
    const named = !!(s.getAttribute('aria-label') || (lb && lb.split(/\s+/).every(i => document.getElementById(i) && document.getElementById(i).textContent.trim())) || (t && t.textContent.trim()));
    const desc = !!(s.querySelector(':scope > desc') || db || (lb && lb.split(/\s+/).length > 1));
    out.svgs.push({role: s.getAttribute('role'), named, desc, hidden: s.getAttribute('aria-hidden') === 'true' || s.closest('defs, symbol') !== null});
  }
  for (const el of shapes) {
    const cs = getComputedStyle(el);
    for (const k of ['fill','stroke']) { const c = rgb(cs[k]); if (c && c.a>0 && sat(c) > 0.35 && Math.max(c.r,c.g,c.b) > 60) accent.add(`${Math.round(c.r/24)}-${Math.round(c.g/24)}-${Math.round(c.b/24)}`); }
    for (const a of ['x','y','width','height','cx','cy','r','rx','x1','y1','x2','y2']) {
      const v = el.getAttribute(a); if (v === null || v === '' || /%/.test(v)) continue;
      const n = parseFloat(v); if (isNaN(n)) continue; out.coords++; if (Math.abs(n/grid - Math.round(n/grid)) > 1e-6) out.offgrid++; }
  }
  out.accents = [...accent];
  const texts = [...document.querySelectorAll('svg text')].filter(t => t.textContent.trim() && t.getBBox().width > 0);
  const boxes = texts.map(t => t.getBoundingClientRect());
  texts.forEach((t, i) => {
    const r = boxes[i], label = t.textContent.trim().slice(0, 40);
    const cx = r.x + r.width/2, cy = r.y + r.height/2;
    // the last filled shape (document order before the text) under the label centre is its background
    let under = null;
    for (const s of shapes) {
      if (s.compareDocumentPosition(t) & Node.DOCUMENT_POSITION_PRECEDING) continue;
      const c = rgb(getComputedStyle(s).fill); if (!c || c.a === 0 || getComputedStyle(s).fillOpacity === '0') continue;
      const b = s.getBoundingClientRect();
      if (cx >= b.x && cx <= b.x+b.width && cy >= b.y && cy <= b.y+b.height) under = {s, c, b};
    }
    let back = bg0;
    if (under) back = over({...under.c, a: under.c.a * parseFloat(getComputedStyle(under.s).fillOpacity || 1)}, bg0);
    const fg = rgb(getComputedStyle(t).fill);
    if (fg) { const k = ratio(over(fg, back), back); if (k < 4.5) out.low.push(`${label} (${k.toFixed(2)}:1)`); }
    if (under && under.s.tagName === 'rect') {
      const b = under.b, tol = 1;
      if (r.x < b.x - tol || r.right > b.right + tol || r.y < b.y - tol || r.bottom > b.bottom + tol) out.spills.push(label);
    }
    for (let j = 0; j < i; j++) { const q = boxes[j];
      const ix = Math.min(r.right, q.right) - Math.max(r.x, q.x), iy = Math.min(r.bottom, q.bottom) - Math.max(r.y, q.y);
      if (ix > 2 && iy > 2) out.overlaps.push(`${texts[j].textContent.trim().slice(0,30)} / ${label}`); }
  });
  out.texts = texts.length;
  return out;
}
"""


def static(path, text, offline):
    fails, warns = [], []
    for m in EXT.finditer(text):
        host = m.group(2)
        if FONT_HOST.match(host):
            (fails if offline else warns).append(f"web font from {host.split('/')[0]} (works offline only with system fonts)")
        else:
            fails.append(f"external resource //{host[:60]}: inline it so the file opens on its own")
    if ANIM.search(text) and not re.search(r"prefers-reduced-motion", text):
        fails.append("animation without a prefers-reduced-motion rule (show the finished still frame)")
    if SHADOW.search(text):
        warns.append("shadow used: separate layers with a 1px border instead")
    return fails, warns


def rendered(path, grid):
    from playwright.sync_api import sync_playwright
    fails, warns, res = [], [], {}
    url = "file://" + os.path.abspath(path)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            pg = b.new_page(viewport={"width": 1280, "height": 900}, color_scheme=scheme, reduced_motion="reduce")
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
            pg.goto(url); pg.wait_for_timeout(200)
            res[scheme] = pg.evaluate(JS, grid)
            pg.close()
        b.close()
    lt = res["light"]
    shown = [s for s in lt["svgs"] if not s["hidden"]]
    if not shown:
        fails.append("no <svg> found")
    for i, s in enumerate(shown, 1):
        if s["role"] != "img" or not s["named"]:
            fails.append(f"svg #{i}: needs role=\"img\" and a name (<title> or aria-labelledby/aria-label)")
        elif not s["desc"]:
            warns.append(f"svg #{i}: no <desc>: add one sentence on what the diagram shows")
    for scheme in ("light", "dark"):
        r = res[scheme]
        if r["low"]:
            fails.append(f"{scheme}: {len(r['low'])} label(s) below 4.5:1: " + "; ".join(r["low"][:4]))
    if lt["overlaps"]:
        fails.append(f"{len(lt['overlaps'])} overlapping label pair(s): " + "; ".join(lt["overlaps"][:4]))
    if lt["spills"]:
        fails.append(f"{len(lt['spills'])} label(s) spill out of their box: " + "; ".join(lt["spills"][:4]))
    if lt["bg"] == res["dark"]["bg"]:
        warns.append("light and dark render the same background: no dark variant (@media (prefers-color-scheme: dark))")
    if len(lt["accents"]) > 2:
        warns.append(f"{len(lt['accents'])} accent colours: keep one accent for 1-2 focal boxes")
    if lt["coords"] and lt["offgrid"] / lt["coords"] > 0.10:
        warns.append(f"{lt['offgrid']}/{lt['coords']} coordinates off the {grid}px grid")
    return fails, warns, lt


def main():
    args = sys.argv[1:]
    offline = "--offline" in args
    args = [a for a in args if a != "--offline"]
    grid = 4
    if "--grid" in args:
        i = args.index("--grid"); grid = int(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    total = 0
    for path in args:
        text = open(path, encoding="utf-8", errors="ignore").read()
        fails, warns = static(path, text, offline)
        f2, w2, info = rendered(path, grid)
        fails += f2; warns += w2
        for w in warns:
            print(f"[WARN] {os.path.relpath(path)}: {w}")
        for f in fails:
            print(f"[FAIL] {os.path.relpath(path)}: {f}")
        print(f"{os.path.relpath(path)}: {len([s for s in info['svgs'] if not s['hidden']])} svg, {info['texts']} labels, "
              f"accents {len(info['accents'])}  result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
        total += len(fails)
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
