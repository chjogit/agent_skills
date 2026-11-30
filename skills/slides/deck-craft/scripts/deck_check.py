#!/usr/bin/env python3
"""Check a built deck (single-file HTML or .pptx) slide by slide.

Usage: python deck_check.py <deck.html|deck.pptx> [--plan deck.md] [--density speaking|reading]
HTML: slides are <section class="slide"> (or [data-slide], .slide). Each slide is shown alone in a
1920x1080 window and measured: 16:9, elements outside the slide, overlapping text boxes, text under
24px (12 pt at 1920), contrast under 4.5:1 (3:1 for 48px+), words per slide, accent colours.
PPTX (python-pptx): 16:9, shapes outside the slide, overlapping text shapes, runs under 12 pt, words.
With --plan: slide titles (h1/h2, or the title placeholder) must match the plan's titles in order,
and density comes from the plan. A last slide that says thanks / Q&A fails.
Exit 0 = pass, 1 = fail, 2 = usage.
"""
import os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from deck_plan import parse as parse_plan, REF, THANKS  # noqa: E402

DENSITY_WORDS = {"speaking": 45, "reading": 140}  # whole slide incl. title and labels

JS = r"""
(i) => {
  const slides = [...document.querySelectorAll('section.slide, [data-slide], .slide')].filter((s, k, a) => !a.some(o => o !== s && o.contains(s)));
  const s = slides[i];
  slides.forEach(o => { o.style.setProperty('display', o === s ? 'block' : 'none', 'important'); });
  for (const p of [s, ...s.querySelectorAll('*')]) {
    p.getAnimations && p.getAnimations().forEach(a => a.finish());
  }
  s.style.setProperty('visibility', 'visible', 'important'); s.style.setProperty('opacity', '1', 'important');
  const rgb = v => { const m = (v||'').match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const lum = c => { const f = v => { v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4); }; return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b); };
  const ratio = (a,b) => { const x=lum(a), y=lum(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); };
  const bgOf = el => { const stack=[]; for (let e = el; e; e = e.parentElement) { if (getComputedStyle(e).backgroundImage !== 'none') return null; const c = rgb(getComputedStyle(e).backgroundColor); if (c && c.a > 0) { stack.push(c); if (c.a >= 1) break; } }
    let out = {r:255,g:255,b:255,a:1}; for (const c of stack.reverse()) out = {r:c.r*c.a+out.r*(1-c.a), g:c.g*c.a+out.g*(1-c.a), b:c.b*c.a+out.b*(1-c.a), a:1}; return out; };
  const sat = c => { const mx=Math.max(c.r,c.g,c.b), mn=Math.min(c.r,c.g,c.b); return mx===0?0:(mx-mn)/mx; };
  const R = s.getBoundingClientRect();
  const out = {n: slides.length, w: R.width, h: R.height, title: '', words: 0, outside: [], small: [], low: [], overlaps: [], accents: [], unmeasured: 0};
  const h = s.querySelector('h1, h2'); out.title = h ? h.innerText.trim().replace(/\s+/g, ' ') : '';
  const leaves = [];
  const walker = document.createTreeWalker(s, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) { const t = walker.currentNode; if (!t.textContent.trim()) continue; const el = t.parentElement;
    if (seen.has(el)) continue; seen.add(el); const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') continue; leaves.push(el); }
  out.words = s.innerText.trim().split(/\s+/).filter(Boolean).length;
  const acc = new Set();
  for (const el of leaves) {
    const cs = getComputedStyle(el), r = el.getBoundingClientRect(), label = el.textContent.trim().slice(0, 36);
    if (r.width === 0 || r.height === 0) continue;
    if (r.left < R.left - 1 || r.right > R.right + 1 || r.top < R.top - 1 || r.bottom > R.bottom + 1) out.outside.push(label);
    const px = parseFloat(cs.fontSize);
    if (!el.closest('svg') && px < 24) out.small.push(`${label} (${px}px)`);
    const fg = rgb(cs.color); if (fg && !el.closest('svg')) { const bg = bgOf(el); if (!bg) { out.unmeasured++; continue; } const k = ratio(fg, bg); const need = px >= 48 || (px >= 37 && parseInt(cs.fontWeight) >= 700) ? 3 : 4.5; if (k < need) out.low.push(`${label} (${k.toFixed(2)}:1)`);
      if (sat(fg) > 0.35) acc.add(`${Math.round(fg.r/24)}-${Math.round(fg.g/24)}-${Math.round(fg.b/24)}`); }
  }
  for (const el of [s, ...s.querySelectorAll('*')]) { for (const m of (getComputedStyle(el).backgroundImage.match(/rgba?\([^)]+\)/g) || [])) { const c = rgb(m); if (c && sat(c) > 0.35) acc.add(`${Math.round(c.r/24)}-${Math.round(c.g/24)}-${Math.round(c.b/24)}`); } }
  for (const el of s.querySelectorAll('*')) { const c = rgb(getComputedStyle(el).backgroundColor); if (c && c.a > 0.5 && sat(c) > 0.35 && Math.max(c.r,c.g,c.b) > 60) acc.add(`${Math.round(c.r/24)}-${Math.round(c.g/24)}-${Math.round(c.b/24)}`); }
  for (const el of s.querySelectorAll('svg rect, svg path, svg circle')) { const c = rgb(getComputedStyle(el).fill); if (c && c.a > 0 && sat(c) > 0.35 && Math.max(c.r,c.g,c.b) > 60) acc.add(`${Math.round(c.r/24)}-${Math.round(c.g/24)}-${Math.round(c.b/24)}`); }
  out.accents = [...acc];
  const boxes = leaves.map(e => e.getBoundingClientRect());
  for (let a = 0; a < leaves.length; a++) for (let b = 0; b < a; b++) {
    if (leaves[a].contains(leaves[b]) || leaves[b].contains(leaves[a])) continue;
    const p = boxes[a], q = boxes[b]; const ix = Math.min(p.right, q.right) - Math.max(p.left, q.left), iy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
    if (ix > 4 && iy > 4) out.overlaps.push(`${leaves[b].textContent.trim().slice(0,24)} / ${leaves[a].textContent.trim().slice(0,24)}`);
  }
  return out;
}
"""


def html_slides(path):
    from playwright.sync_api import sync_playwright
    res = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, reduced_motion="reduce")
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:")) else r.abort())
        pg.goto("file://" + os.path.abspath(path)); pg.wait_for_timeout(300)
        first = pg.evaluate(JS, 0)
        res.append(first)
        for i in range(1, first["n"]):
            res.append(pg.evaluate(JS, i))
        b.close()
    return res


def pptx_slides(path):
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation(path)
    W, H = prs.slide_width, prs.slide_height
    res = []
    for slide in prs.slides:
        out = {"w": W, "h": H, "title": "", "words": 0, "outside": [], "small": [], "low": [], "overlaps": [], "accents": []}
        texts = []
        for sh in slide.shapes:
            if sh.left is None:
                continue
            label = (sh.text_frame.text.strip()[:36] if sh.has_text_frame else sh.name)
            if sh.left < 0 or sh.top < 0 or sh.left + sh.width > W + Emu(12700) or sh.top + sh.height > H + Emu(12700):
                out["outside"].append(label)
            if sh.has_text_frame and sh.text_frame.text.strip():
                texts.append(sh)
                out["words"] += len(sh.text_frame.text.split())
                for para in sh.text_frame.paragraphs:
                    for run in para.runs:
                        if run.font.size is not None and run.font.size.pt < 12 and run.text.strip():
                            out["small"].append(f"{run.text.strip()[:30]} ({run.font.size.pt:g}pt)")
        title = slide.shapes.title
        if title is not None and title.has_text_frame:
            out["title"] = title.text_frame.text.strip()
        elif texts:
            out["title"] = min(texts, key=lambda s: s.top).text_frame.text.strip()
        out["title"] = re.sub(r"\s+", " ", out["title"])
        for a in range(len(texts)):
            for b in range(a):
                p, q = texts[a], texts[b]
                ix = min(p.left + p.width, q.left + q.width) - max(p.left, q.left)
                iy = min(p.top + p.height, q.top + q.height) - max(p.top, q.top)
                if ix > Emu(25400) and iy > Emu(25400):
                    out["overlaps"].append(f"{q.text_frame.text.strip()[:24]} / {p.text_frame.text.strip()[:24]}")
        res.append(out)
    return res


def norm(t):
    return re.sub(r"\s+", " ", REF.sub("", t)).strip().rstrip(".").lower()


def main():
    args = sys.argv[1:]
    def opt(name):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    plan_path, density = opt("--plan"), opt("--density")
    if len(args) != 1:
        print(__doc__); sys.exit(2)
    path = args[0]
    plan_titles = None
    if plan_path:
        meta, _, slides, _, _ = parse_plan(open(plan_path, encoding="utf-8").read())
        plan_titles = [s["title"] for s in slides]
        density = density or meta.get("density")
    density = density or "speaking"
    res = pptx_slides(path) if path.lower().endswith(".pptx") else html_slides(path)
    fails, warns = [], []
    if not res:
        fails.append("no slides found (<section class=\"slide\"> per slide)")
    accents = set()
    for n, r in enumerate(res, 1):
        where = f"slide {n}"
        if r["h"] and abs(r["w"] / r["h"] - 16 / 9) > 0.02:
            fails.append(f"{where}: not 16:9 ({r['w']:.0f}x{r['h']:.0f})")
        if not r["title"]:
            warns.append(f"{where}: no title (h1/h2 or the title placeholder)")
        for k, msg in (("outside", "outside the slide"), ("overlaps", "overlapping text"),
                       ("small", "text under 24px / 12pt"), ("low", "contrast below 4.5:1 (3:1 large)")):
            if r[k]:
                fails.append(f"{where}: {len(r[k])} {msg}: " + "; ".join(r[k][:3]))
        limit = DENSITY_WORDS.get(density, 140)
        if r["words"] > limit:
            fails.append(f"{where}: {r['words']} words, a {density} deck allows {limit}: split it")
        accents |= set(r["accents"])
        if r.get("unmeasured"):
            warns.append(f"{where}: {r['unmeasured']} label(s) on a background image or gradient: contrast not measured, check by eye")
    if res and THANKS.search(res[-1]["title"] or ""):
        fails.append(f"last slide '{res[-1]['title']}': end on the ask or conclusions, not thanks or Q&A")
    if plan_titles is not None:
        if len(plan_titles) != len(res):
            fails.append(f"{len(res)} slides built, the plan has {len(plan_titles)}")
        for n, (want, got) in enumerate(zip(plan_titles, [r["title"] for r in res]), 1):
            if norm(want) != norm(got):
                fails.append(f"slide {n}: title '{got[:40]}' differs from the plan '{REF.sub('', want).strip()[:40]}'")
    if len(accents) > 2:
        warns.append(f"{len(accents)} accent colours across the deck: keep one, used for meaning")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"{os.path.basename(path)}: {len(res)} slides, {density}, accents {len(accents)}  "
          f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
