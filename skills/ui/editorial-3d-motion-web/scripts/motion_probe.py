#!/usr/bin/env python3
"""Runtime check of a motion / 3D-background page in headless Chromium (Playwright).

Usage: python motion_probe.py <index.html | http://url> [--out probe/] [--strict]
Desktop 1440x900, phone 390x844, and desktop with prefers-reduced-motion: reduce.

FAIL
  errors          console errors or uncaught exceptions
  frames          p95 frame interval over 50 ms while scrolling (WARN over 25 ms)
  layout-shift    cumulative layout shift over 0.1 (WARN over 0.02)
  scroll-3d       background canvas looks the same at 5%, 50% and 95% scroll
  stuck-reveal    [data-reveal] content still invisible after scrolling past it
  reduced-motion  with reduce: --motion-scale is not 0, reveals wait for animation, or the canvas keeps moving
  hidden-pause    window.__motion.running stays true after the tab is hidden
  contrast        text below 4.5:1 (3:1 for large text) against its real background, per theme
  clipped-text    glyph ink cut off by an overflow: hidden/clip box once animations have finished (pixel compare
                  with clipping turned off; text-overflow: ellipsis, line-clamp and [data-truncate] count as intended)
WARN
  slow-settle     finite animations still running 1.5 s after load: a viewer or a screenshot catches a half-drawn page
  long-tasks      main-thread tasks over 50 ms during the scroll
  progress        [data-progress] does not reach ~100% at the bottom
  motion-control  no [data-motion-option] buttons, or they do not change --motion-scale
  3d-toggle       [data-3d-toggle] missing or the loop keeps running after turning 3D off
  theme-sync      the canvas does not change colour when the theme changes
  density         the phone draws as many 3D segments as the desktop, or canvas DPR above 2
  telemetry       no window.__motion; checks that need it are skipped
Screenshots (top, middle, bottom per size) go to --out, always after animations have finished. Exit 0 = no FAIL (with --strict, no WARN), 1 = otherwise.
"""
import os, statistics, sys


INIT = """
window.__probe = { cls: 0, long: [] };
try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) __probe.cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); } catch (e) {}
try { new PerformanceObserver(l => { for (const e of l.getEntries()) __probe.long.push(e.duration); }).observe({ type: 'longtask' }); } catch (e) {}
"""

SWEEP = """async (steps) => {
  const max = document.documentElement.scrollHeight - innerHeight;
  const frames = []; let last = performance.now();
  __probe.long = [];
  for (let i = 0; i <= steps; i++) {
    await new Promise(r => requestAnimationFrame(r));
    const now = performance.now(); frames.push(now - last); last = now;
    scrollTo(0, max * i / steps);
  }
  return frames.slice(2);
}"""

HASH = """() => {
  const c = document.querySelector('canvas'); if (!c || !c.width) return null;
  const d = c.toDataURL(); let h = 0;
  for (let i = 0; i < d.length; i += 61) h = (h * 31 + d.charCodeAt(i)) | 0;
  return h;
}"""

SCROLL_TO = "(f) => scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * f)"

REVEAL = """() => {
  const REVEALS = "[data-reveal], [data-aos], [data-animate], .reveal, .fade, .fade-in, .fade-up";
  const bad = [];
  for (const el of document.querySelectorAll(REVEALS)) {
    let low = 1;
    for (const t of el.querySelectorAll('*')) {
      if (!t.textContent.trim() || t.children.length) continue;
      let o = 1, n = t;
      while (n && n !== document.documentElement) { o *= parseFloat(getComputedStyle(n).opacity); n = n.parentElement; }
      low = Math.min(low, o);
    }
    if (!el.querySelector('*')) low = parseFloat(getComputedStyle(el).opacity);
    if (low < 0.5) bad.push((el.textContent || '').trim().slice(0, 40));
  }
  return bad;
}"""

INVIEW_REVEAL = """() => {
  const REVEALS = "[data-reveal], [data-aos], [data-animate], .reveal, .fade, .fade-in, .fade-up";
  const bad = [];
  for (const el of document.querySelectorAll(REVEALS)) {
    const r = el.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) continue;
    for (const t of el.querySelectorAll('*')) {
      if (!t.textContent.trim() || t.children.length) continue;
      let o = 1, n = t; while (n && n !== document.documentElement) { o *= parseFloat(getComputedStyle(n).opacity); n = n.parentElement; }
      const tr = getComputedStyle(t).transform;
      if (o < 0.95 || (tr !== 'none' && tr !== 'matrix(1, 0, 0, 1, 0, 0)')) { bad.push(el.textContent.trim().slice(0, 40)); break; }
    }
  }
  return bad;
}"""

CONTRAST = """() => {
  const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { cv.clearRect(0,0,1,1); cv.fillStyle = 'rgba(0,0,0,0)'; cv.fillStyle = c; cv.fillRect(0,0,1,1); const d = cv.getImageData(0,0,1,1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
  const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const over = (top, under) => [0,1,2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
  function background(el) {
    const layers = []; let n = el;
    while (n) { const c = rgba(getComputedStyle(n).backgroundColor); if (c[3] > 0) layers.push(c); if (c[3] >= 0.999) break; n = n.parentElement; }
    let base = n ? layers.pop() : rgba(getComputedStyle(document.documentElement).backgroundColor);
    if (!n && base[3] === 0) base = [255,255,255,1];
    let col = base.slice(0, 3);
    for (let i = layers.length - 1; i >= 0; i--) col = over(layers[i], col);
    return { col, overCanvas: !n || n === document.body || n === document.documentElement };
  }
  const out = []; const seen = new Set();
  for (const el of document.querySelectorAll('body *')) {
    if (seen.size > 400) break;
    const own = [...el.childNodes].some(t => t.nodeType === 3 && t.textContent.trim());
    if (!own) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || el.closest('[hidden],[aria-hidden="true"]')) continue;
    let o = 1, n = el; while (n && n !== document.documentElement) { o *= parseFloat(getComputedStyle(n).opacity); n = n.parentElement; }
    if (o < 0.5) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const fg = rgba(cs.color), bg = background(el);
    if (fg[3] === 0 && /text/.test(cs.backgroundClip + cs.webkitBackgroundClip)) { out.push({ text: el.textContent.trim().slice(0, 36), ratio: null, need: 3, overCanvas: bg.overCanvas, clip: true }); continue; }
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700;
    const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5;
    const v = ratio(over(fg, bg.col), bg.col);
    const key = el.tagName + el.textContent.trim().slice(0, 30); if (seen.has(key)) continue; seen.add(key);
    if (v < need) out.push({ text: el.textContent.trim().slice(0, 36), ratio: +v.toFixed(2), need, overCanvas: bg.overCanvas });
  }
  return out;
}"""


SETTLE_JS = """() => {
  for (const a of document.getAnimations()) {
    const t = a.effect && a.effect.getTiming();
    if (t && t.iterations !== Infinity) { try { a.finish(); } catch (e) {} }
  }
}"""

FREEZE_JS = """(on) => {
  let s = document.getElementById('__freeze');
  if (on && !s) { s = document.createElement('style'); s.id = '__freeze'; s.textContent = 'canvas, video, iframe { visibility: hidden !important; } *, *::before, *::after { caret-color: transparent !important; }'; document.head.appendChild(s); }
  if (!on && s) s.remove();
  for (const a of document.getAnimations()) { const t = a.effect && a.effect.getTiming(); if (t && t.iterations === Infinity) { try { on ? a.pause() : a.play(); } catch (e) {} } }
}"""

CLIPPERS_JS = """() => {
  const out = [], meant = [];
  document.querySelectorAll('[data-clipcheck]').forEach(e => e.removeAttribute('data-clipcheck'));
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (!/hidden|clip/.test(cs.overflowX + ' ' + cs.overflowY)) continue;
    const text = (el.innerText || '').trim();
    if (!text) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) continue;
    let o = 1, n = el; while (n && n !== document.documentElement) { const c = getComputedStyle(n); if (c.visibility === 'hidden' || c.display === 'none') { o = 0; break; } o *= parseFloat(c.opacity); n = n.parentElement; }
    if (o < 0.5) continue;
    if (cs.textOverflow === 'ellipsis' || (cs.webkitLineClamp && cs.webkitLineClamp !== 'none') || el.hasAttribute('data-truncate')) { meant.push(text.slice(0, 40)); continue; }
    el.setAttribute('data-clipcheck', out.length);
    const fs = parseFloat(getComputedStyle(el).fontSize) || 16;
    out.push({ i: out.length, x: r.left, y: r.top, w: r.width, h: r.height, pad: Math.min(48, Math.max(8, fs * 0.6)), text: text.replace(/\\s+/g, ' ').slice(0, 40) });
  }
  return { boxes: out, meant };
}"""


def clipped_text(page, max_boxes=60):
    """Text whose glyph ink is cut by an overflow: hidden/clip box, after animations have finished.
    Screenshot the box with a margin as it is and again with overflow: visible on that box; ink that appears
    outside the box only in the second shot was being cut off. Returns (clipped, intentional_truncations)."""
    import io
    from PIL import Image, ImageChops
    page.evaluate(SETTLE_JS)
    page.evaluate(FREEZE_JS, True)
    page.wait_for_timeout(60)
    found = page.evaluate(CLIPPERS_JS)
    vw, vh = page.viewport_size["width"], page.viewport_size["height"]
    bad = []
    for b in found["boxes"][:max_boxes]:
        x0, y0 = max(0, b["x"] - b["pad"]), max(0, b["y"] - b["pad"])
        x1, y1 = min(vw, b["x"] + b["w"] + b["pad"]), min(vh, b["y"] + b["h"] + b["pad"])
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        clip = {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}
        a = Image.open(io.BytesIO(page.screenshot(clip=clip, animations="disabled"))).convert("RGB")
        page.evaluate("(i) => document.querySelector(`[data-clipcheck='${i}']`).style.setProperty('overflow', 'visible', 'important')", b["i"])
        page.wait_for_timeout(30)
        c = Image.open(io.BytesIO(page.screenshot(clip=clip, animations="disabled"))).convert("RGB")
        page.evaluate("(i) => document.querySelector(`[data-clipcheck='${i}']`).style.removeProperty('overflow')", b["i"])
        if a.size != c.size:
            continue
        diff = ImageChops.difference(a, c).convert("L").point(lambda v: 255 if v > 40 else 0)
        sx, sy = a.width / (x1 - x0), a.height / (y1 - y0)
        ix0, iy0 = int((b["x"] - x0) * sx) + 1, int((b["y"] - y0) * sy) + 1
        ix1, iy1 = int((b["x"] + b["w"] - x0) * sx) - 1, int((b["y"] + b["h"] - y0) * sy) - 1
        px = diff.load()
        outside = sum(1 for yy in range(diff.height) for xx in range(diff.width)
                      if px[xx, yy] and not (ix0 <= xx <= ix1 and iy0 <= yy <= iy1))
        if outside > 6:
            bad.append(f"'{b['text']}' ({outside} px of glyph cut off)")
    page.evaluate(FREEZE_JS, False)
    return bad, found["meant"]


def main():
    args = sys.argv[1:]
    out_dir, strict = "probe", "--strict" in args
    args = [a for a in args if a != "--strict"]
    if "--out" in args:
        i = args.index("--out"); out_dir = args[i + 1]; del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    target = args[0]
    url = target if "://" in target else "file://" + os.path.abspath(target)
    os.makedirs(out_dir, exist_ok=True)
    fails, warns = [], []
    F, W = fails.append, warns.append

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        segs = {}

        def open_page(w, h, reduce=False):
            ctx = browser.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce" if reduce else "no-preference")
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script(INIT)
            pg.goto(url)
            pg.wait_for_timeout(700)
            return ctx, pg, errs

        for w, h, label in ((1440, 900, "desktop"), (390, 844, "phone")):
            ctx, pg, errs = open_page(w, h)
            has_canvas = pg.evaluate("!!document.querySelector('canvas')")
            tele = pg.evaluate("!!window.__motion")
            pg.wait_for_timeout(800)
            unsettled = pg.evaluate("document.getAnimations().filter(a => a.playState === 'running' && a.effect && a.effect.getTiming().iterations !== Infinity).length")
            if unsettled: W(f"slow-settle: {label} {unsettled} entrance animation(s) still running 1.5 s after load")
            pg.evaluate(SETTLE_JS)
            pg.screenshot(path=os.path.join(out_dir, f"{label}-top.png"), animations="disabled")
            cut, meant = [], []
            for f in (0.0, 0.25, 0.5, 0.75, 1.0):
                pg.evaluate(SCROLL_TO, f); pg.wait_for_timeout(250)
                c, m = clipped_text(pg)
                cut += [x for x in c if x not in cut]; meant += [x for x in m if x not in meant]
            for x in cut[:6]: F(f"clipped-text: {label} {x}")
            if meant: print(f"{label}: intended truncation (ellipsis / line-clamp): {len(meant)}")
            pg.evaluate(SCROLL_TO, 0); pg.wait_for_timeout(300)
            frames = pg.evaluate(SWEEP, 150)
            p95 = statistics.quantiles(frames, n=20)[18] if len(frames) > 20 else max(frames)
            med = statistics.median(frames)
            print(f"{label}: frame median {med:.1f} ms, p95 {p95:.1f} ms, CLS {pg.evaluate('__probe.cls'):.3f}, long tasks {len(pg.evaluate('__probe.long'))}")
            if p95 > 50: F(f"frames: {label} p95 frame interval {p95:.0f} ms while scrolling (budget 16.7 ms, fail over 50)")
            elif p95 > 25: W(f"frames: {label} p95 frame interval {p95:.0f} ms while scrolling")
            cls = pg.evaluate("__probe.cls")
            if cls > 0.1: F(f"layout-shift: {label} CLS {cls:.3f}")
            elif cls > 0.02: W(f"layout-shift: {label} CLS {cls:.3f}")
            longs = [d for d in pg.evaluate("__probe.long") if d > 50]
            if longs: W(f"long-tasks: {label} {len(longs)} tasks over 50 ms during scroll (max {max(longs):.0f} ms)")
            pg.wait_for_timeout(600)
            stuck = pg.evaluate(REVEAL)
            if stuck: F(f"stuck-reveal: {label} {len(stuck)} block(s) still invisible after scrolling past: {stuck[:2]}")
            prog = pg.evaluate("(() => { const e = document.querySelector('[data-progress]'); if (!e) return null; const m = getComputedStyle(e).transform; return m === 'none' ? 1 : new DOMMatrix(m).a; })()")
            if prog is None:
                if label == "desktop": W("progress: no [data-progress] bar")
            elif prog < 0.95: W(f"progress: {label} progress bar at {prog:.2f} at the bottom")
            if has_canvas:
                hashes = []
                for f in (0.05, 0.5, 0.95):
                    pg.evaluate(SCROLL_TO, f); pg.wait_for_timeout(1200)
                    hashes.append(pg.evaluate(HASH))
                    pg.evaluate(SETTLE_JS)
                    pg.screenshot(path=os.path.join(out_dir, f"{label}-{int(f * 100)}.png"), animations="disabled")
                if len(set(hashes)) == 1: F(f"scroll-3d: {label} canvas identical at 5/50/95% scroll")
                ratio = pg.evaluate("(() => { const c = document.querySelector('canvas'); return c.width / Math.max(1, c.clientWidth); })()")
                if ratio > 2.01: W(f"density: {label} canvas backing store {ratio:.1f}x CSS size (cap DPR at 2)")
                if tele:
                    pg.evaluate(SCROLL_TO, 0); pg.wait_for_timeout(1200)
                    segs[label] = pg.evaluate("__motion.segments")
            if label == "desktop":
                # motion control
                btns = pg.evaluate("[...document.querySelectorAll('[data-motion-option]')].map(b => b.dataset.motionOption)")
                if not btns: W("motion-control: no [data-motion-option] buttons")
                else:
                    got = {}
                    for b in btns:
                        pg.click(f"[data-motion-option='{b}']"); pg.wait_for_timeout(150)
                        got[b] = pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--motion-scale').trim()")
                    print("motion-scale per option:", got)
                    if len(set(got.values())) < len(got): W(f"motion-control: options do not change --motion-scale: {got}")
                    pg.click(f"[data-motion-option='{btns[0]}']")
                # hidden tab pause
                if tele:
                    pg.wait_for_timeout(300)
                    pg.evaluate("Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange'))")
                    pg.wait_for_timeout(400)
                    c1 = pg.evaluate("__motion.drawCount"); pg.wait_for_timeout(500); c2 = pg.evaluate("__motion.drawCount")
                    if pg.evaluate("__motion.running") or c2 > c1 + 1: F(f"hidden-pause: loop still running while hidden (draws {c1} -> {c2})")
                    pg.evaluate("Object.defineProperty(document, 'hidden', { configurable: true, get: () => false }); document.dispatchEvent(new Event('visibilitychange'))")
                    pg.wait_for_timeout(300)
                # 3D toggle
                if has_canvas:
                    if not pg.evaluate("!!document.querySelector('[data-3d-toggle]')"): W("3d-toggle: no [data-3d-toggle] control")
                    elif tele:
                        pg.click("[data-3d-toggle]"); pg.wait_for_timeout(500)
                        if pg.evaluate("__motion.running || __motion.threeD"): W("3d-toggle: loop keeps running after turning 3D off")
                        pg.click("[data-3d-toggle]"); pg.wait_for_timeout(300)
                # themes and contrast
                themes = pg.evaluate("[...document.querySelectorAll('[data-theme-option]')].map(b => b.dataset.themeOption)") or [None]
                prev = None
                for th in themes:
                    if th:
                        pg.click(f"[data-theme-option='{th}']"); pg.wait_for_timeout(400)
                    hsh = pg.evaluate(HASH) if has_canvas else None
                    if th and prev is not None and hsh == prev: W(f"theme-sync: canvas unchanged after switching to theme '{th}'")
                    prev = hsh
                    bad = []
                    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
                        pg.evaluate(SCROLL_TO, f); pg.wait_for_timeout(500)
                        bad += pg.evaluate(CONTRAST)
                    clipped = {b["text"] for b in bad if b.get("clip")}
                    if clipped: W(f"contrast: theme {th or 'default'}: gradient-clipped text cannot be measured, check by eye: {sorted(clipped)[:2]}")
                    uniq = {b["text"]: b for b in bad if not b.get("clip")}
                    for b in list(uniq.values())[:4]:
                        F(f"contrast: theme {th or 'default'}: '{b['text']}' {b['ratio']}:1 < {b['need']}" + (" (over the 3D layer: put a surface behind it)" if b["overCanvas"] else ""))
                    print(f"contrast theme {th or 'default'}: {len(uniq)} below threshold")
            if errs: F(f"errors: {label}: {errs[:2]}")
            if not tele and label == "desktop": W("telemetry: no window.__motion (running/segments/scene); hidden-pause and density checks skipped")
            ctx.close()

        if "desktop" in segs and "phone" in segs:
            print(f"3D segments at top: desktop {segs['desktop']}, phone {segs['phone']}")
            if segs["phone"] >= segs["desktop"]: W(f"density: phone draws {segs['phone']} segments, desktop {segs['desktop']}; thin the geometry under 768px")

        # reduced motion
        ctx, pg, errs = open_page(1440, 900, reduce=True)
        scale = pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--motion-scale').trim()")
        if scale and scale not in ("0", "0.0"): F(f"reduced-motion: --motion-scale is {scale} under prefers-reduced-motion: reduce")
        pg.evaluate(SCROLL_TO, 0.5); pg.wait_for_timeout(120)
        late = pg.evaluate(INVIEW_REVEAL)
        if late: F(f"reduced-motion: content still animating in 120 ms after scrolling: {late[:2]}")
        if pg.evaluate("!!document.querySelector('canvas')"):
            pg.wait_for_timeout(500)
            a = pg.evaluate(HASH); pg.wait_for_timeout(900); b = pg.evaluate(HASH)
            if a != b: F("reduced-motion: the 3D background keeps moving on its own")
        running = pg.evaluate("document.getAnimations().filter(a => a.playState === 'running' && (a.effect?.getTiming().duration || 0) > 0 && a.effect?.getTiming().iterations === Infinity).length")
        if running: F(f"reduced-motion: {running} infinite animation(s) still running")
        pg.screenshot(path=os.path.join(out_dir, "reduced-50.png"), animations="disabled")
        if errs: F(f"errors: reduced: {errs[:2]}")
        ctx.close()
        browser.close()

    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"screens: {out_dir}/  result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails or (strict and warns) else 0)


if __name__ == "__main__":
    main()
