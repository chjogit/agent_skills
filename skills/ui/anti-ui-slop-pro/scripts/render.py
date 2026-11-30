#!/usr/bin/env python3
"""anti-ui-slop-pro render check: real Chromium at 1440 / 1024 / 768 / 390.

Usage: python render.py <index.html|URL> [--out shots] [--stage hero] [--states loading,empty,error,success]
                        [--facts DESIGN-CONTRACT.md]
Writes <out>/<width>-fold.png and <width>-full.png (state shots as state-<name>-<width>.png) and
<out>/render-report.json, then prints FAIL/WARN lines. Checks:
  overflow     page scrolls sideways, or an element sticks out of the viewport
  text-spill   text wider than its box (clipped or spilling)
  clipped-text glyph ink cut off by an overflow: hidden/clip box once animations have finished (pixel compare with
               clipping turned off; ellipsis, line-clamp and [data-truncate] count as intended). 1440 and 390.
Every screenshot is taken after finite animations have finished, so no half-drawn entrance is captured.
  long-value   the same after every e-mail on the page is replaced by a 64-character one (390 only)
  broken-img   an <img> that did not load; empty-visual: an img/video/canvas drawn at 0 size
  hero-fold    h1 and the primary action not both inside the first screen at 1440x900 and 1280x800
  tap-size     controls under 44px at 390 (links inside running text excluded)
  inert        a button/link with no href target and no event listener on it or any ancestor
  state        --states: <html data-state="X"> must visibly change the page
  line-break   short text (headings, .lead, buttons, labels, status/alert, li/p up to 90 chars) may change
               lines only after a sentence end or comma, at <br>, or between clause units
               (inline-block / white-space: nowrap spans). Opt out with data-lines="free".
  spacing      references/spacing.md, measured per width: page gutter and content width, section gaps, card
               padding and grid gap, button padding ratio (line-box equivalent when text-box trim is used),
               heading-to-body gap (CSS distance between the boxes), input height
  contrast     every rendered text vs the background really behind it (WCAG: 4.5:1, large text 3:1),
               input borders 3:1; text over images/gradients is listed for a manual check (1440, 390)
  color-area   share of background / secondary / accent pixels on the 1440 page (aim 60/30/10)
  optical-center  text in buttons, badges, tags and box-styled links must be centred by its glyph ink
               (the font's real rendered letter shapes, measured from a 3x screenshot), not by the line box:
               |offset| <= max(1px, 6% of font size). Checked at 1440 and 390. Needs Pillow.
Checks taken from Taste Skill 2.5 (Leonxlnx, MIT) and rebuilt here:
  effects      WebGL contexts by page kind (<html data-kind>): only software / tech / gaming may use them, 4 at most,
               and none with prefers-reduced-motion (static fallback); a phone without one is a WARN
  placeholder  lorem ipsum, TODO/TBD, "your company here", example names, 555 phone numbers, 123 Main St
  facts        street addresses and phone numbers on the page must appear in --facts FILE (the Contract's
               real material); without --facts they are listed as WARN for a manual check
  weight       page bytes (WARN over 3 MB, FAIL over 6 MB), one image over 500 KB, images drawn far smaller
               than their file, below-the-fold images without loading="lazy", first-screen images that are lazy,
               and images without width/height or aspect-ratio (they leave gaps and shift on slow networks)
  sections     at 1440: content edges of every section centred (left and right gaps within 4px) and the same as
               the other sections; a section taller than 1.6 screens or shorter than 0.4 (one section per screen)
  long-headline  h1 replaced by a headline about twice as long (1440, 390): the page must not overflow and the h1
               must not cover the primary action
--stage hero checks only 1440, 1280x800 and 390 (hero-first review).
Requires: pip install playwright pillow (Chromium). Exit 0 = pass, 1 = fail.
"""
import functools, http.server, json, os, sys, threading
from urllib.parse import quote

from playwright.sync_api import sync_playwright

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


SIZES = [(1440, 900), (1024, 768), (768, 1024), (390, 844)]
HERO_SIZES = [(1440, 900), (1280, 800), (390, 844)]
LONG_EMAIL = "firstname.middlename.lastname@subdomain.example-company-name.com"
EFFECT_KINDS = ("software", "tech", "gaming")

WEBGL_INIT = r"""
(() => {
  window.__webgl = 0;
  const orig = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (type, ...rest) {
    const ctx = orig.call(this, type, ...rest);
    if (ctx && /^(webgl|webgl2|experimental-webgl)$/.test(type) && !this.__counted) { this.__counted = 1; window.__webgl++; }
    return ctx;
  };
})();
"""

TEXT_JS = r"""() => ({kind: document.documentElement.dataset.kind || "", webgl: window.__webgl || 0,
  text: document.body.innerText})"""

PLACEHOLDER = [
    (r"lorem ipsum|dolor sit amet|consectetur adipiscing", "lorem ipsum"),
    (r"\b(TODO|TBD|FIXME)\b|\[(placeholder|insert|your)[^\]]*\]", "TODO / [placeholder]"),
    (r"your (company|brand|name|product|logo) here|company name here|headline goes here", "\"your … here\""),
    (r"\b(john|jane) doe\b|홍길동|김철수|이영희", "example person name"),
    (r"\b\d{3}[-. ]555[-. ]\d{4}\b|\(555\)|010-0000-0000|000-0000", "fake phone number"),
    (r"\b123 (main|fake|example) (st|street|ave|avenue|road)\b", "123 Main St"),
    (r"\b[\w.]+@(example|email|domain|test)\.(com|org)\b", "example e-mail"),
]
ADDRESS = r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s){1,3}(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Lane|Ln|Way|Drive|Dr)\b\.?|[가-힣]+(?:로|길)\s?\d+(?:-\d+)?(?:번길\s?\d+)?"
PHONE = r"(?<!\d)(?:\+?\d{1,3}[ -])?(?:\(?\d{2,4}\)?[ -])\d{3,4}[ -]\d{4}(?!\d)"

WEIGHT_JS = r"""() => {
  const res = performance.getEntriesByType('resource'), nav = performance.getEntriesByType('navigation')[0];
  const size = e => e.encodedBodySize || e.transferSize || 0;
  let total = nav ? size(nav) : 0; const big = [];
  for (const e of res) { total += size(e); if (e.initiatorType === 'img' && size(e) > 500 * 1024) big.push(`${e.name.split('/').pop()} ${(size(e) / 1024) | 0} KB`); }
  const vh = innerHeight, dpr = devicePixelRatio || 1, oversized = [], lazyMissing = [], lazyTop = [], noBox = [];
  for (const img of document.images) {
    const r = img.getBoundingClientRect(), name = (img.currentSrc || img.src).split('/').pop().slice(0, 40);
    if (r.width < 2) continue;
    const top = r.top + scrollY;
    if (img.naturalWidth > r.width * dpr * 2.5 && img.naturalWidth > 1200) oversized.push(`${name} ${img.naturalWidth}px file drawn ${Math.round(r.width)}px`);
    if (top > vh * 1.2 && img.loading !== 'lazy') lazyMissing.push(name);
    if (top < vh && img.loading === 'lazy') lazyTop.push(name);
    const cs = getComputedStyle(img);
    if (!(img.getAttribute('width') && img.getAttribute('height')) && cs.aspectRatio === 'auto') noBox.push(name);
  }
  return {total, big, oversized, lazyMissing, lazyTop, noBox};
}"""

SECTIONS_JS = r"""() => {
  const vw = document.documentElement.clientWidth, vh = innerHeight;
  let secs = [...document.querySelectorAll('main > section, main > header, body > section, main > div > section')];
  secs = secs.filter(s => s.getBoundingClientRect().height > 40);
  const out = [];
  secs.forEach((s, i) => {
    const r = s.getBoundingClientRect();
    let L = Infinity, R = -Infinity;
    for (const el of s.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      if (cs.position === 'absolute' || cs.position === 'fixed' || el.closest('[aria-hidden="true"]')) continue;
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const b = el.getBoundingClientRect();
      if (b.width < 2 || b.height < 2 || b.width >= vw - 2) continue;
      L = Math.min(L, b.left); R = Math.max(R, b.right);
    }
    const name = (s.id ? '#' + s.id : s.tagName.toLowerCase() + ':nth(' + (i + 1) + ')');
    out.push({name, h: Math.round(r.height), left: isFinite(L) ? Math.round(L) : null,
              right: isFinite(R) ? Math.round(vw - R) : null, first: i === 0, last: i === secs.length - 1});
  });
  return {vh, sections: out};
}"""

LONG_H1_JS = r"""() => {
  const h1 = document.querySelector('h1'); if (!h1) return null;
  const vw0 = document.documentElement.clientWidth, base = document.documentElement.scrollWidth - vw0;
  const baseRight = h1.getBoundingClientRect().right - vw0;
  const t = h1.innerText.trim(); let long = t;
  while (long.length < Math.min(Math.max(t.length * 2, 40), 140)) long += ' ' + t;
  h1.textContent = long.slice(0, Math.min(Math.max(t.length * 2, 40), 140));
  const vw = document.documentElement.clientWidth, a = h1.getBoundingClientRect();
  const hero = h1.closest('section, header, main') || document.body;
  const covered = [...hero.querySelectorAll('a, button')].filter(el => {
    const b = el.getBoundingClientRect();
    return b.width > 0 && b.left < a.right && b.right > a.left && b.top < a.bottom - 1 && b.bottom > a.top + 1;
  }).map(el => (el.innerText || '').trim().slice(0, 30));
  return {docOverflow: document.documentElement.scrollWidth - vw - Math.max(base, 0),
          h1Right: Math.round(a.right - vw - Math.max(baseRight, 0)), covered};  // growth over the page as it was
}"""

CHECK_JS = r"""
(longValue) => {
  const vw = innerWidth, vh = innerHeight, out = {spill: [], off: [], broken: [], empty: [], tap: [], hero: null};
  const vis = el => { const s = getComputedStyle(el); return s.display !== 'none' && s.visibility !== 'hidden' && el.getClientRects().length; };
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  if (longValue) {
    const re = /[\w.+-]+@[\w-]+\.[\w.]+/g, walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n; while ((n = walk.nextNode())) if (re.test(n.nodeValue)) n.nodeValue = n.nodeValue.replace(re, longValue);
    document.querySelectorAll('input[type=email]').forEach(i => { i.value = longValue; });
  }
  const docOverflow = document.documentElement.scrollWidth - vw;
  for (const el of document.body.querySelectorAll('*')) {
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    let clipped = false;
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const ps = getComputedStyle(p);
      if (/(auto|scroll)/.test(ps.overflowX)) { clipped = true; break; }
    }
    if (!clipped && s.position !== 'fixed' && r.width > 0 && (r.right > vw + 1 || r.left < -1)) out.off.push(name(el));
    const ownText = [...el.childNodes].some(c => c.nodeType === 3 && c.nodeValue.trim());
    if (ownText && !/(auto|scroll)/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0)
      out.spill.push(name(el) + ' "' + el.textContent.trim().slice(0, 40) + '"');
    if (el.tagName === 'IMG' && el.complete && el.naturalWidth === 0) out.broken.push(el.getAttribute('src') || name(el));
    if (/^(IMG|VIDEO|CANVAS|PICTURE)$/.test(el.tagName) && (r.width < 2 || r.height < 2)) out.empty.push(name(el));
    if (vw <= 400 && el.matches('a, button, input, select, textarea, [role=button], [role=tab]')) {
      const inText = el.tagName === 'A' && el.parentElement && /^(P|LI|TD|SPAN|SMALL)$/.test(el.parentElement.tagName) && el.parentElement.textContent.trim().length > el.textContent.trim().length + 20;
      if (!inText && (r.height < 44 || r.width < 44) && r.width > 0) out.tap.push(name(el) + ` ${Math.round(r.width)}x${Math.round(r.height)}`);
    }
  }
  const h1 = document.querySelector('h1');
  if (h1) {
    const scope = h1.closest('section, header, main') || document.body;
    const cta = document.querySelector('[data-primary]') || scope.querySelector('a.btn, a.button, button, a[class*=cta], a[class*=primary], a[href]:not([href^="#"])');
    const hb = h1.getBoundingClientRect().bottom + scrollY, cb = cta ? cta.getBoundingClientRect().bottom + scrollY : null;
    out.hero = {h1: Math.round(hb), cta: cb === null ? null : Math.round(cb), vh};
  }
  out.docOverflow = docOverflow;
  return out;
}
"""

LINES_JS = r"""
() => {
  // Where does each short text change lines? A break is fine only after a sentence end or comma,
  // at an explicit <br>, or between two author-marked clause units (inline-block / nowrap spans).
  const SEL = 'h1,h2,h3,h4,.lead,[data-lines],button,label,[role=status],[role=alert],li,p,td,th,dt,dd';
  const PUNCT = /[.,!?…:;、。，)\]」』”’"']$/;
  const vis = el => { const s = getComputedStyle(el); return s.display !== 'none' && s.visibility !== 'hidden' && el.getClientRects().length; };
  const unit = (node, root) => {
    for (let e = node.parentElement; e && e !== root.parentElement; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.display === 'inline-block' || s.whiteSpace === 'nowrap') return e;
    }
    return null;
  };
  const brBetween = (root, a, b) => [...root.querySelectorAll('br')].some(br =>
    (a.compareDocumentPosition(br) & Node.DOCUMENT_POSITION_FOLLOWING) && (br.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING));
  const out = [];
  for (const el of document.querySelectorAll(SEL)) {
    if (!vis(el) || el.closest('[data-lines="free"]')) continue;
    const txt = el.textContent.replace(/\s+/g, ' ').trim();
    if (!txt) continue;
    if (/^(P|LI|TD|DD)$/.test(el.tagName) && txt.length > 90 && !el.matches('.lead,[data-lines]')) continue;
    if ([...el.querySelectorAll(SEL)].some(d => vis(d) && d.textContent.trim())) continue;
    const chars = [], walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let n, gap = false;
    while ((n = walk.nextNode())) {
      for (let i = 0; i < n.length; i++) {
        if (/\s/.test(n.data[i])) { gap = true; continue; }
        const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1);
        const rect = r.getClientRects()[0];
        if (rect && rect.width > 0) { chars.push({ch: n.data[i], top: rect.top, node: n, i, gap}); gap = false; }
      }
    }
    const token = k => {  // the space-free run of characters around index k
      let a = k; while (a > 0 && !chars[a].gap) a--;
      let b = k; while (b + 1 < chars.length && !chars[b + 1].gap) b++;
      return chars.slice(a, b + 1).map(c => c.ch).join('');
    };
    let lines = 1;
    for (let k = 1; k < chars.length; k++) {
      const a = chars[k - 1], b = chars[k];
      if (b.top <= a.top + 2) continue;
      lines++;
      const ok = PUNCT.test(a.ch)
        || (!b.gap && /@|:\/\/|\/|\.[a-z]{2,}/i.test(token(k)))  // inside an e-mail / URL: a long value, not a phrase
        || (a.node !== b.node && brBetween(el, a.node, b.node))
        || (unit(a.node, el) !== unit(b.node, el) && (unit(a.node, el) || unit(b.node, el)));
      if (!ok) {
        const before = chars.slice(Math.max(0, k - 6), k).map(c => c.ch).join('');
        const after = chars.slice(k, k + 6).map(c => c.ch).join('');
        out.push(`${el.tagName.toLowerCase()} "…${before} / ${after}…"`);
      }
    }
  }
  return out;
}
"""

OPTICAL_JS = r"""
() => {
  // Candidates for the optical-centre check: single-line text in a visible box.
  const out = [];
  const els = [...document.querySelectorAll('button, [role=button], input[type=submit], input[type=button], a, .badge, .tag, .chip, .pill, [data-optical]')];
  for (const el of els) {
    const s = getComputedStyle(el);
    if (s.display === 'none' || s.visibility === 'hidden' || s.display === 'inline' || !el.getClientRects().length) continue;
    const boxed = s.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(s.borderTopWidth) > 0 || el.matches('.badge, .tag, .chip, .pill, [data-optical]');
    const text = (el.value || el.textContent).replace(/\s+/g, ' ').trim();
    if (!boxed || !text) continue;
    const r = el.getBoundingClientRect(), fs = parseFloat(s.fontSize);
    const lh = parseFloat(s.lineHeight) || fs * 1.3;
    if (r.height > lh * 1.9 + parseFloat(s.paddingTop) + parseFloat(s.paddingBottom) || r.width < 8) continue;
    el.setAttribute('data-uiopt', out.length);
    out.push({text: text.slice(0, 24), tag: el.tagName.toLowerCase(), fs, bt: parseFloat(s.borderTopWidth), bb: parseFloat(s.borderBottomWidth),
              radius: Math.min(parseFloat(s.borderTopLeftRadius) || 0, r.height / 2), h: r.height});
  }
  return out.slice(0, 16);
}
"""


def optical_check(browser, url, w, h):
    """Measure the rendered glyph ink of each box at 3x and compare its centre with the box centre."""
    try:
        from PIL import Image
    except ImportError:
        return None
    import io
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=3)
    page.goto(url, wait_until="networkidle", timeout=30000)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    found = []
    for i, c in enumerate(page.evaluate(OPTICAL_JS)):
        loc = page.locator(f'[data-uiopt="{i}"]')
        try:
            im = Image.open(io.BytesIO(loc.screenshot(animations="disabled"))).convert("RGB")
        except Exception:  # noqa: BLE001 - off-screen or detached element
            continue
        W, H = im.size
        sc = 3.0
        xl = int(c["bt"] * sc) + 3                                  # just inside the left edge, mid-height
        bg = im.getpixel((min(xl, W - 1), H // 2))
        near = lambda px, lim: sum((u - v) ** 2 for u, v in zip(px, bg)) <= lim ** 2
        r = int(c["radius"] * sc)
        x0, x1 = (r + 2, W - r - 2) if W - 2 * r > 12 else (2, W - 2)
        box_rows = [y for y in range(H) if near(im.getpixel((xl, y)), 40)]  # rows inside the box (fill / inside border)
        if len(box_rows) < 6:
            continue
        top, bot = box_rows[0], box_rows[-1]
        ink = []
        for y in range(top + 1, bot):
            far = sum(1 for x in range(x0, x1) if not near(im.getpixel((x, y)), 60))
            if 0 < far <= 0.8 * (x1 - x0):                          # full-width rows are border lines, not glyphs
                ink.append(y)
        if not ink:
            continue
        offset = ((ink[0] + ink[-1]) / 2 - (top + bot) / 2) / sc
        limit = max(1.0, c["fs"] * 0.06)
        if abs(offset) > limit:
            found.append(f'{c["tag"]} "{c["text"]}" ink centre {"low" if offset > 0 else "high"} by {abs(offset):.1f}px (limit {limit:.1f}px)')
    page.close()
    return found


SPACING_JS = r"""
() => {
  // Measured spacing for references/spacing.md. All values in CSS px.
  const vw = innerWidth, px = v => parseFloat(v) || 0;
  const vis = el => { const s = getComputedStyle(el); return s.display !== 'none' && s.visibility !== 'hidden' && el.getClientRects().length; };
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '');
  const LEAF = 'h1,h2,h3,h4,p,li,img,video,picture,button,a,input,textarea,select,label,figure,table,blockquote';
  const out = {};
  let L = Infinity, R = -Infinity;
  for (const el of document.querySelectorAll(LEAF)) {
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.width >= vw - 1) continue;              // full-bleed media is not "content"
    L = Math.min(L, r.left); R = Math.max(R, r.right);
  }
  out.gutterL = Math.round(L); out.gutterR = Math.round(vw - R); out.contentW = Math.round(R - L);
  const top = el => { const s = el.parentElement && el.parentElement.closest('section'); return !s; };
  const secs = [...document.querySelectorAll('section')].filter(s => vis(s) && top(s));
  const box = sec => { let t = Infinity, b = -Infinity;
    for (const el of sec.querySelectorAll(LEAF)) { if (!vis(el)) continue; const r = el.getBoundingClientRect(); if (r.height < 1) continue;
      t = Math.min(t, r.top + scrollY); b = Math.max(b, r.bottom + scrollY); }
    return [t, b]; };
  out.sectionGaps = [];
  for (let i = 1; i < secs.length; i++) {
    const a = box(secs[i - 1]), b = box(secs[i]);
    if (isFinite(a[1]) && isFinite(b[0])) out.sectionGaps.push({between: name(secs[i - 1]) + ' → ' + name(secs[i]), gap: Math.round(b[0] - a[1])});
  }
  out.cards = [];
  for (const el of document.querySelectorAll('[class*=card], [class*=bento], [class*=tile], [data-card]')) {
    if (!vis(el) || /card[-_](body|title|header|footer|text|content|media|image|img|meta|label|icon|actions|grid|list|row|wrap|link)/.test(el.className)) continue;
    const s = getComputedStyle(el), ps = getComputedStyle(el.parentElement);
    const pad = Math.min(px(s.paddingTop), px(s.paddingRight), px(s.paddingBottom), px(s.paddingLeft));
    const gap = /(flex|grid)/.test(ps.display) && el.parentElement.children.length > 1 ? Math.max(px(ps.rowGap), px(ps.columnGap)) : null;
    out.cards.push({name: name(el), pad, gap, bento: /bento/.test(el.className + ' ' + el.parentElement.className)});
  }
  out.buttons = [];
  for (const el of document.querySelectorAll('button, .btn, .button, [role=button], input[type=submit], input[type=button]')) {
    if (!vis(el)) continue;
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    if (s.backgroundColor === 'rgba(0, 0, 0, 0)' && px(s.borderTopWidth) === 0) continue;   // text links styled as buttons only
    const pt = px(s.paddingTop), pb = px(s.paddingBottom), pl = px(s.paddingLeft), pr = px(s.paddingRight);
    const lh = px(s.lineHeight) || px(s.fontSize) * 1.2;
    const trimmed = (s.textBoxTrim || 'none') !== 'none';
    const contentH = r.height - pt - pb - px(s.borderTopWidth) - px(s.borderBottomWidth);
    const py = (pt + pb) / 2, pxh = (pl + pr) / 2;
    const pyEq = trimmed ? py - (lh - contentH) / 2 : py;
    out.buttons.push({name: name(el) + ' "' + el.textContent.trim().slice(0, 16) + '"', h: Math.round(r.height), py: +pyEq.toFixed(1), px: pxh, trimmed});
  }
  out.titleBody = [];
  for (const h of document.querySelectorAll('h1, h2, h3')) {
    if (!vis(h)) continue;
    let n = h.nextElementSibling; while (n && !vis(n)) n = n.nextElementSibling;
    if (!n || !/^(P|UL|OL)$/.test(n.tagName) || !n.textContent.trim()) continue;
    const hs = getComputedStyle(h), ns = getComputedStyle(n);
    const half = (st) => ((px(st.lineHeight) || px(st.fontSize) * 1.2) - px(st.fontSize)) / 2;
    const raw = n.getBoundingClientRect().top - h.getBoundingClientRect().bottom;
    out.titleBody.push({name: name(h) + ' → ' + name(n), gap: Math.round(raw), visual: Math.round(raw + half(hs) + half(ns))});
  }
  out.inputs = [...document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=checkbox]):not([type=radio]):not([type=range]), select')]
    .filter(vis).map(el => { const s = getComputedStyle(el); return {name: name(el), h: Math.round(el.getBoundingClientRect().height), pl: px(s.paddingLeft)}; });
  return out;
}
"""

# references/spacing.md, as numbers: (min, max) in CSS px; None = no bound
SPACING = {
    "mobile":  {"gutter": (16, 24), "section": 48, "card": (16, 20), "grid": (12, 16), "title": (8, 12), "input": (44, 48), "ratio": (1.5, 2.0)},
    "tablet":  {"gutter": (24, None), "section": 48, "card": (16, 32), "grid": (12, 24), "title": (8, 16), "input": (40, 48), "ratio": (1.5, 2.0)},
    "desktop": {"gutter": (24, None), "section": 80, "card": (24, 32), "grid": (20, 24), "title": (12, 16), "input": (40, 48), "ratio": (1.5, 2.0),
                "content_max": 1280},
}


def spacing_check(m, w, tag, fails, warns):
    band = "mobile" if w <= 480 else "desktop" if w >= 1024 else "tablet"
    S = SPACING[band]
    lo, hi = S["gutter"]
    for side, g in (("left", m["gutterL"]), ("right", m["gutterR"])):
        if g < lo - 0.5 or (hi and g > hi + 0.5 and band == "mobile"):
            fails.append(f"spacing @{tag}: page {side} gutter {g}px (standard {lo}" + (f"-{hi}" if hi else "+") + "px)")
    if band == "desktop" and m["contentW"] > S["content_max"] + 1:
        fails.append(f"spacing @{tag}: content is {m['contentW']}px wide (max-width 1200-1280px, centred)")
    if band == "desktop" and abs(m["gutterL"] - m["gutterR"]) > 2 and m["contentW"] < w - 48:
        warns.append(f"spacing @{tag}: content not centred (left {m['gutterL']}px, right {m['gutterR']}px)")
    for sg in m["sectionGaps"]:
        if sg["gap"] < S["section"]:
            fails.append(f"spacing @{tag}: section gap {sg['gap']}px between {sg['between']} (min {S['section']}px)")
    for c in m["cards"]:
        mn = max(S["card"][0], 24 if c["bento"] and band != "mobile" else 0)
        if c["pad"] < mn - 0.5:
            fails.append(f"spacing @{tag}: {c['name']} padding {c['pad']:.0f}px (min {mn}px)")
        if c["gap"] is not None:
            if c["gap"] > c["pad"] + 0.5:
                fails.append(f"spacing @{tag}: grid gap {c['gap']:.0f}px is wider than card padding {c['pad']:.0f}px ({c['name']})")
            elif not (S["grid"][0] - 0.5 <= c["gap"] <= S["grid"][1] + 0.5):
                warns.append(f"spacing @{tag}: grid gap {c['gap']:.0f}px (standard {S['grid'][0]}-{S['grid'][1]}px)")
    for b in m["buttons"]:
        if b["py"] <= 0:
            continue
        ratio = b["px"] / b["py"]
        if not (S["ratio"][0] - 0.1 <= ratio <= S["ratio"][1] + 0.2):
            how = "line-box equivalent " if b["trimmed"] else ""
            fails.append(f"spacing @{tag}: {b['name']} padding {how}{b['py']:.0f}px / {b['px']:.0f}px = 1 : {ratio:.2f} (standard 1 : 1.5-2)")
    for t in m["titleBody"]:
        a, z = S["title"]
        if not (a - 2 <= t["gap"] <= z + 2):
            fails.append(f"spacing @{tag}: {t['name']} gap {t['gap']}px (standard {a}-{z}px)")
    for i in m["inputs"]:
        a, z = S["input"]
        if not (a - 0.5 <= i["h"] <= z + 0.5):
            fails.append(f"spacing @{tag}: {i['name']} height {i['h']}px (standard {a}-{z}px)")
        if not (10 <= i["pl"] <= 16):
            warns.append(f"spacing @{tag}: {i['name']} side padding {i['pl']:.0f}px (standard 12-16px)")


CONTRAST_JS = r"""
() => {
  // WCAG contrast of rendered text against the background actually behind it (references/color.md).
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', {willReadFrequently: true});
  const rgba = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
                      const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (top, bot) => [0, 1, 2].map(i => top[i] * top[3] + bot[i] * (1 - top[3])).concat(1);
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
                     return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const vis = el => { const s = getComputedStyle(el); return s.display !== 'none' && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0 && el.getClientRects().length; };
  const bgOf = el => {   // composite backgrounds from the element up to the root; null if an image/gradient is involved
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const c = rgba(s.backgroundColor);
      if (c[3] > 0) layers.push(c);
      if (c[3] >= 1) break;
    }
    let base = [255, 255, 255, 1];
    for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base);
    return base;
  };
  const name = el => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '');
  const out = {low: [], unknown: [], borders: [], accent: null, bg: null};
  const seen = new Set();
  for (const el of document.body.querySelectorAll('*')) {
    if (!vis(el) || ['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(el.tagName)) continue;
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.data.trim())) continue;
    const s = getComputedStyle(el), bg = bgOf(el);
    const txt = el.textContent.trim().slice(0, 24);
    if (!bg) { out.unknown.push(name(el) + ' "' + txt + '"'); continue; }
    const fg = over(rgba(s.color), bg), r = ratio(fg, bg);
    const fs = parseFloat(s.fontSize), big = fs >= 24 || (fs >= 18.66 && parseInt(s.fontWeight) >= 700);
    const need = big ? 3 : 4.5, key = name(el) + txt;
    if (r < need && !seen.has(key)) { seen.add(key); out.low.push(`${name(el)} "${txt}" ${r.toFixed(2)}:1 (need ${need}:1)`); }
  }
  for (const el of document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]), select, textarea')) {
    if (!vis(el)) continue;
    const s = getComputedStyle(el); if (parseFloat(s.borderBottomWidth) === 0) continue;
    const outer = bgOf(el.parentElement || document.body); if (!outer) continue;
    const r = ratio(over(rgba(s.borderBottomColor), outer), outer);
    if (r < 3) out.borders.push(`${name(el)} border ${r.toFixed(2)}:1 (need 3:1)`);
  }
  out.bg = bgOf(document.body);
  const primary = document.querySelector('[data-primary]') || [...document.querySelectorAll('a, button')].find(e => vis(e) && rgba(getComputedStyle(e).backgroundColor)[3] > 0.5);
  if (primary) out.accent = rgba(getComputedStyle(primary).backgroundColor);
  return out;
}
"""


def color_area(path, bg, accent):
    """Share of the page drawn in the background colour, the accent colour, and everything else (60/30/10)."""
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(path).convert("RGB")
    im = im.resize((max(1, im.width // 4), max(1, im.height // 4)))
    px = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    near = lambda p, c, d: c is not None and sum((a - b) ** 2 for a, b in zip(p, c[:3])) <= d * d
    base = sum(1 for p in px if near(p, bg, 14))
    acc = sum(1 for p in px if not near(p, bg, 14) and near(p, accent, 40))
    n = len(px)
    return {"base": base / n, "accent": acc / n, "secondary": (n - base - acc) / n}


MARK_JS = r"""
() => {
  const c = [...document.querySelectorAll('button, a, [role=button], [role=tab], [role=menuitem]')].filter(el => {
    const s = getComputedStyle(el); if (s.display === 'none' || el.disabled) return false;
    if (el.tagName === 'A') {
      const h = (el.getAttribute('href') || '').trim();
      if (h && !h.startsWith('javascript:') && h !== '#' && !(h.startsWith('#') && !document.getElementById(h.slice(1)))) return false;
    }
    if (el.tagName === 'BUTTON' && el.form && (el.type || 'submit') === 'submit') return false;
    if (el.hasAttribute('popovertarget') || el.hasAttribute('commandfor')) return false;
    return true;
  });
  c.forEach((el, i) => el.setAttribute('data-uigate', i));
  return c.map(el => el.tagName.toLowerCase() + ' "' + (el.textContent.trim() || el.getAttribute('aria-label') || '').slice(0, 30) + '"');
}
"""


def serve(path):
    root = os.path.dirname(os.path.abspath(path))
    class Quiet(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                          ".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8"}

        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=root)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}/{quote(os.path.basename(path))}"


def has_listener(cdp, selector):
    """True when the element, an ancestor, document or window has a click-like listener."""
    expr = f"(() => {{ const a = []; for (let e = document.querySelector('{selector}'); e; e = e.parentElement) a.push(e); a.push(document, window); return a; }})()"
    arr = cdp.send("Runtime.evaluate", {"expression": expr})["result"]["objectId"]
    props = cdp.send("Runtime.getProperties", {"objectId": arr, "ownProperties": True})["result"]
    for p in props:
        if not p["name"].isdigit():
            continue
        ls = cdp.send("DOMDebugger.getEventListeners", {"objectId": p["value"]["objectId"]})["listeners"]
        if any(l["type"] in ("click", "pointerdown", "pointerup", "mousedown", "mouseup", "keydown", "submit") for l in ls):
            return True
    return False


def taste_checks(browser, page, url, w, tag, facts, fails, warns, report):
    """effects, placeholder, facts, weight, sections, long-headline (see the docstring)."""
    import re
    t = page.evaluate(TEXT_JS)
    kind, gl = t["kind"], t["webgl"]
    if w == 1440:
        if not kind:
            warns.append("effects: no <html data-kind> (software/gaming/tech/product/service/place), WebGL rule not applied")
        elif gl and kind not in EFFECT_KINDS:
            fails.append(f"effects: {gl} WebGL context(s) on a '{kind}' page (shaders only on {', '.join(EFFECT_KINDS)})")
        if gl > 4:
            fails.append(f"effects: {gl} WebGL contexts (4 at most)")
        if gl:
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            pg = ctx.new_page(); pg.add_init_script(WEBGL_INIT)
            pg.goto(url, wait_until="networkidle", timeout=30000); pg.wait_for_timeout(400)
            if pg.evaluate("window.__webgl || 0"):
                fails.append("effects: WebGL still runs with prefers-reduced-motion (needs a static fallback)")
            ctx.close()
        text = t["text"]
        hits = sorted({label for rx, label in PLACEHOLDER if re.search(rx, text, re.I)})
        for label in hits:
            fails.append(f"placeholder: {label} in the page text")
        found = sorted({m.group(0).strip() for rx in (ADDRESS, PHONE) for m in re.finditer(rx, text)})
        if found and facts is None:
            warns.append(f"facts: address/phone on the page, check they are real or pass --facts: {found[:4]}")
        for f in found if facts is not None else []:
            if f not in facts:
                fails.append(f"facts: '{f}' is not in --facts (invented address or number?)")
        wt = page.evaluate(WEIGHT_JS)
        report["weight"] = wt
        mb = wt["total"] / 1024 / 1024
        if mb > 6:
            fails.append(f"weight: page loads {mb:.1f} MB (max 6 MB, aim under 3 MB)")
        elif mb > 3:
            warns.append(f"weight: page loads {mb:.1f} MB (aim under 3 MB)")
        for x in wt["big"][:4]:
            fails.append(f"weight: image {x} (max 500 KB)")
        for x in wt["oversized"][:4]:
            warns.append(f"weight: {x} (serve a smaller file or srcset)")
        for x in wt["lazyMissing"][:4]:
            warns.append(f"weight: below-the-fold image {x} without loading=\"lazy\"")
        for x in wt["lazyTop"][:4]:
            warns.append(f"weight: first-screen image {x} is lazy (it arrives late)")
        for x in wt["noBox"][:4]:
            fails.append(f"weight: image {x} has no width/height or aspect-ratio (gap and layout shift on slow networks)")
        sec = page.evaluate(SECTIONS_JS)
        report["sections"] = sec
        rows = [x for x in sec["sections"] if x["left"] is not None]
        lefts = sorted(x["left"] for x in rows)
        common = lefts[len(lefts) // 2] if lefts else None
        for x in rows:
            if abs(x["left"] - x["right"]) > 4:
                fails.append(f"sections @1440: {x['name']} content edges not centred (left {x['left']}px, right {x['right']}px)")
            elif common is not None and abs(x["left"] - common) > 4:
                warns.append(f"sections @1440: {x['name']} content edge {x['left']}px, other sections {common}px")
            if not x["first"] and not x["last"]:
                ratio = x["h"] / sec["vh"]
                if ratio > 1.6 or ratio < 0.4:
                    warns.append(f"sections @1440: {x['name']} is {ratio:.1f} screens tall (one section per screen)")
    lh = page.evaluate(LONG_H1_JS)
    report.setdefault("longHeadline", {})[tag] = lh
    if lh:
        if lh["docOverflow"] > 1 or lh["h1Right"] > 1:
            fails.append(f"long-headline @{tag}: a headline twice as long makes the page {max(lh['docOverflow'], lh['h1Right'])}px wider than before")
        if lh["covered"]:
            fails.append(f"long-headline @{tag}: a headline twice as long covers {lh['covered'][:2]}")
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(300)
    page.evaluate(SETTLE_JS)


def main():
    args = sys.argv[1:]
    def opt(name, default):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    out = opt("--out", "shots")
    stage = opt("--stage", "")
    states = [s for s in opt("--states", "").split(",") if s]
    facts_path = opt("--facts", "")
    facts = open(facts_path, encoding="utf-8").read() if facts_path else None
    if not args:
        print(__doc__); sys.exit(2)
    target = args[0]
    srv = None
    if not target.startswith(("http://", "https://")):
        srv, url = serve(target)
    else:
        url = target
    os.makedirs(out, exist_ok=True)
    fails, warns, report = [], [], {"url": url, "widths": {}}
    sizes = HERO_SIZES if stage == "hero" else SIZES + [(1280, 800)]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in sizes:
            page = browser.new_page(viewport={"width": w, "height": h})
            page.add_init_script(WEBGL_INIT)
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(400)
            page.evaluate(SETTLE_JS)
            tag = f"{w}" if (w, h) != (1280, 800) else "1280x800"
            if (w, h) != (1280, 800):
                page.screenshot(path=os.path.join(out, f"{tag}-fold.png"), animations="disabled")
                page.screenshot(path=os.path.join(out, f"{tag}-full.png"), full_page=True, animations="disabled")
            if (w, h) in ((1440, 900), (390, 844)):
                cut = []
                total = page.evaluate("document.documentElement.scrollHeight")
                for y in range(0, max(1, total), h):
                    page.evaluate(f"scrollTo(0, {y})"); page.wait_for_timeout(200)
                    c, _ = clipped_text(page)
                    cut += [x for x in c if x not in cut]
                    if y > 20 * h: break
                page.evaluate("scrollTo(0, 0)"); page.wait_for_timeout(200)
                page.evaluate(SETTLE_JS)
                for x in cut[:6]:
                    fails.append(f"clipped-text @{tag}: {x}")
            r = page.evaluate(CHECK_JS, None)
            report["widths"][tag] = r
            if (w, h) in ((1440, 900), (390, 844)):
                optical = optical_check(browser, url, w, h)
                r["optical"] = optical
                if optical is None:
                    warns.append("optical-center: Pillow is not installed, check skipped (pip install pillow)")
                for o in (optical or [])[:6]:
                    fails.append(f"optical-center @{tag}: {o} — 글꼴 기준 가운데가 아님")
            breaks = page.evaluate(LINES_JS)
            r["badBreaks"] = breaks
            for b in breaks[:6]:
                fails.append(f"line-break @{tag}: {b} — 문장·쉼표가 아닌 곳에서 줄이 바뀜")
            if len(breaks) > 6:
                fails.append(f"line-break @{tag}: … {len(breaks) - 6} more (render-report.json)")
            if (w, h) in ((1440, 900), (390, 844)):
                ct = page.evaluate(CONTRAST_JS)
                r["contrast"] = ct
                for x in ct["low"][:8]:
                    fails.append(f"contrast @{tag}: {x}")
                for x in ct["borders"][:4]:
                    fails.append(f"contrast @{tag}: {x}")
                if ct["unknown"]:
                    warns.append(f"contrast @{tag}: {len(ct['unknown'])} text element(s) over an image/gradient, check by eye: {ct['unknown'][:3]}")
                if (w, h) == (1440, 900):
                    area = color_area(os.path.join(out, "1440-full.png"), ct["bg"], ct["accent"])
                    report["colorArea"] = area
                    if area:
                        msg = f"base {area['base']:.1%} / secondary {area['secondary']:.1%} / accent {area['accent']:.1%} (aim 60/30/10)"
                        if area["base"] < 0.45 or area["accent"] > 0.15:
                            warns.append(f"color-area @1440: {msg}")
                        else:
                            print(f"color-area @1440: {msg}")
            sp = page.evaluate(SPACING_JS)
            r["spacing"] = sp
            spacing_check(sp, w, tag, fails, warns)
            if r["docOverflow"] > 1:
                fails.append(f"overflow @{tag}: page is {r['docOverflow']}px wider than the screen")
            for name in r["off"][:5]:
                fails.append(f"overflow @{tag}: {name} sticks out of the viewport")
            for name in r["spill"][:5]:
                fails.append(f"text-spill @{tag}: {name}")
            for name in r["broken"][:5]:
                fails.append(f"broken-img @{tag}: {name}")
            for name in r["empty"][:5]:
                fails.append(f"empty-visual @{tag}: {name}")
            hero = r["hero"]
            if (w, h) in ((1440, 900), (1280, 800)):
                if not hero:
                    fails.append(f"hero-fold @{tag}: no h1")
                elif hero["h1"] > h or hero["cta"] is None or hero["cta"] > h:
                    fails.append(f"hero-fold @{tag}: h1 bottom {hero['h1']}px, action bottom {hero['cta']}px, screen {h}px")
            if w <= 400:
                for t in r["tap"][:8]:
                    fails.append(f"tap-size @390: {t}")
                lv = page.evaluate(CHECK_JS, LONG_EMAIL)
                report["widths"]["390-long-value"] = lv
                if lv["docOverflow"] > max(r["docOverflow"], 0) + 1 or len(lv["spill"]) > len(r["spill"]):
                    extra = [s for s in lv["spill"] if s not in r["spill"]][:3]
                    fails.append(f"long-value @390: a 64-char e-mail breaks the layout ({lv['docOverflow']}px overflow; {extra})")
            if (w, h) == (1440, 900):
                labels = page.evaluate(MARK_JS)
                cdp = page.context.new_cdp_session(page)
                inert = [labels[i] for i in range(len(labels)) if not has_listener(cdp, f'[data-uigate="{i}"]')]
                report["inert"] = inert
                for name in inert:
                    fails.append(f"inert: {name} has no target and no listener")
            if (w, h) in ((1440, 900), (390, 844)) and stage != "hero":
                taste_checks(browser, page, url, w, tag, facts, fails, warns, report)
            if states and w in (1440, 390):
                page.reload(wait_until="networkidle")  # drop the long-value injection
                page.wait_for_timeout(300)
                base = page.screenshot(full_page=True, animations="disabled")
                for s in states:
                    page.evaluate("s => { document.documentElement.dataset.state = s; }", s)
                    page.wait_for_timeout(250)
                    shot = page.screenshot(path=os.path.join(out, f"state-{s}-{tag}.png"), full_page=True, animations="disabled")
                    for x in page.evaluate(CONTRAST_JS)["low"][:4]:
                        fails.append(f"contrast @{tag} [state {s}]: {x}")
                    if shot == base:
                        fails.append(f"state @{tag}: data-state=\"{s}\" changes nothing on the page")
                page.evaluate("() => { delete document.documentElement.dataset.state; }")
            page.close()
        browser.close()
    if srv:
        srv.shutdown()
    fails, warns = list(dict.fromkeys(fails)), list(dict.fromkeys(warns))
    json.dump(report, open(os.path.join(out, "render-report.json"), "w"), indent=1, ensure_ascii=False)
    for x in warns:
        print(f"[WARN] {x}")
    for x in fails:
        print(f"[FAIL] {x}")
    print(f"shots: {out}/  result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
