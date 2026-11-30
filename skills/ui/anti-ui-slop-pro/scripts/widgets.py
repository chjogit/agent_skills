#!/usr/bin/env python3
"""anti-ui-slop-pro widget check: operate every interactive part in a real browser, keyboard first.

Usage: python widgets.py <page.html|URL> [--width 1440] [--axe-path axe.min.js] [--no-axe]
Finds parts by their ARIA contract (what Radix/shadcn, Floating UI, cmdk, Sonner, Embla, dnd kit and
Recharts render when used correctly), drives them with the keyboard, and reports:
  dialog     trigger opens it, focus moves inside, a modal keeps Tab inside, Escape closes it,
             focus returns to the trigger, the dialog has a name
  menu       aria-haspopup menu/listbox button: Enter or ArrowDown opens it (aria-expanded true), the popup
             is inside the viewport, ArrowDown moves focus between items, Escape closes and returns focus
  tooltip    aria-describedby -> role=tooltip: shown on keyboard focus (not hover only), inside the viewport,
             Escape hides it
  toast      a toast container ([data-sonner-toaster], .toast, [data-toast]) needs an aria-live region
  carousel   aria-roledescription=carousel: named prev/next buttons that move the slides, named slides,
             autoplay stops under prefers-reduced-motion and has a pause button
  sortable   drag-to-reorder items ([draggable=true], [aria-roledescription=sortable], [data-sortable])
             must be keyboard reachable and carry instructions (aria-describedby)
  command    cmdk / role=combobox with a listbox: typing filters the options, ArrowDown moves the active option
  chart      svg[role=img], .recharts-wrapper, [data-chart]: an accessible name and a text or table alternative;
             more than 8 series colours is a WARN
  icon       a button or link with only an icon needs an accessible name; icon strokes in one set share one width
  axe        axe-core (critical/serious = FAIL, moderate/minor = WARN) when axe.min.js is found: --axe-path,
             $AXE_CORE_PATH, node_modules/axe-core upward from the page or cwd, or the global npm root.
             Without it the line says n/a and nothing fails (npm i -D axe-core).
Checked at --width (default 1440); at 390 only popup placement inside the viewport is checked again. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
Requires: pip install playwright (Chromium).
"""
import functools
import http.server
import os
import subprocess
import sys
import threading
from urllib.parse import quote

from playwright.sync_api import sync_playwright

FIND_JS = r"""() => {
  let n = 0; const tag = el => { if (!el.dataset.wg) el.dataset.wg = 'w' + (n++); return el.dataset.wg; };
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const name = el => (el.getAttribute('aria-label') || el.innerText || el.getAttribute('title') || el.id || el.tagName).trim().slice(0, 40);
  const out = {dialogs: [], menus: [], tips: [], carousels: [], sortables: [], commands: [], charts: [], toasts: [], icons: [], strokes: []};
  for (const t of document.querySelectorAll('[aria-haspopup], [aria-controls]')) {
    if (!vis(t)) continue;
    const pop = t.getAttribute('aria-haspopup'), tgt = document.getElementById(t.getAttribute('aria-controls') || '');
    const isDialog = pop === 'dialog' || (tgt && (tgt.tagName === 'DIALOG' || tgt.getAttribute('role') === 'dialog' || tgt.getAttribute('role') === 'alertdialog'));
    if (isDialog) out.dialogs.push({t: tag(t), d: tgt ? tag(tgt) : null, name: name(t)});
    else if (pop && pop !== 'false' && t.getAttribute('role') !== 'combobox') out.menus.push({t: tag(t), p: tgt ? tag(tgt) : null, name: name(t)});
  }
  for (const el of document.querySelectorAll('[aria-describedby]')) {
    const tip = document.getElementById(el.getAttribute('aria-describedby').split(/\s+/)[0]);
    if (tip && tip.getAttribute('role') === 'tooltip') out.tips.push({t: tag(el), tip: tag(tip), name: name(el)});
  }
  for (const c of document.querySelectorAll('[aria-roledescription="carousel"]')) out.carousels.push({c: tag(c), name: c.getAttribute('aria-label') || ''});
  const sortSel = '[draggable="true"], [aria-roledescription="sortable"], [data-sortable] > *';
  for (const s of document.querySelectorAll(sortSel)) if (vis(s)) out.sortables.push({s: tag(s), name: name(s)});
  for (const c of document.querySelectorAll('[cmdk-input], input[role="combobox"]')) out.commands.push({i: tag(c)});
  for (const c of document.querySelectorAll('svg[role="img"], .recharts-wrapper, [data-chart]')) {
    if (c.closest('button, a') || c.getBoundingClientRect().width < 80) continue;
    out.charts.push({c: tag(c)});
  }
  for (const t of document.querySelectorAll('[data-sonner-toaster], .toast, [data-toast], .toaster')) out.toasts.push({t: tag(t)});
  for (const b of document.querySelectorAll('button, a[href], [role="button"]')) {
    if (!vis(b) || b.innerText.trim()) continue;
    if (!b.querySelector('svg, img, i, span')) continue;
    const img = b.querySelector('img[alt]:not([alt=""])');
    const labelled = b.getAttribute('aria-label') || b.getAttribute('aria-labelledby') || b.getAttribute('title') || img;
    out.icons.push({b: tag(b), named: !!labelled, html: b.outerHTML.slice(0, 60)});
    const svg = b.querySelector('svg');
    if (svg) { const sw = svg.getAttribute('stroke-width') || (svg.querySelector('[stroke-width]') || {getAttribute: () => null}).getAttribute('stroke-width');
      if (sw && svg.getAttribute('fill') === 'none') out.strokes.push(sw); }
  }
  return out;
}"""

STATE_JS = r"""(id) => { const el = document.querySelector(`[data-wg="${id}"]`); if (!el) return null;
  const r = el.getBoundingClientRect(), s = getComputedStyle(el);
  const shown = r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && !el.hidden && s.opacity !== '0';
  const a = document.activeElement;
  return {shown, inView: r.left >= -1 && r.top >= -1 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1,
          rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)],
          focusInside: !!(a && el.contains(a)), focusIs: a === el, expanded: el.getAttribute('aria-expanded'),
          named: !!(el.getAttribute('aria-label') || el.getAttribute('aria-labelledby')),
          modal: el.getAttribute('aria-modal') === 'true' || (el.tagName === 'DIALOG' && el.matches(':modal'))}; }"""

ACTIVE_JS = "() => { const a = document.activeElement; return a ? (a.dataset.wg || a.id || a.outerHTML.slice(0, 50)) : null; }"


def serve(path):
    root = os.path.dirname(os.path.abspath(path))

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}/{quote(os.path.basename(path))}"


def find_axe(explicit, target):
    cands = [explicit, os.environ.get("AXE_CORE_PATH")]
    for start in (os.path.dirname(os.path.abspath(target)) if os.path.exists(target) else os.getcwd(), os.getcwd()):
        d = start
        while True:
            cands.append(os.path.join(d, "node_modules", "axe-core", "axe.min.js"))
            if os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=20).stdout.strip()
        cands.append(os.path.join(root, "axe-core", "axe.min.js"))
    except (OSError, subprocess.TimeoutExpired):
        pass
    return next((c for c in cands if c and os.path.isfile(c)), None)


def check(page, w, fails, warns, seen, placement_only=False):
    st = lambda i: page.evaluate(STATE_JS, i)  # noqa: E731
    sel = lambda i: f'[data-wg="{i}"]'  # noqa: E731
    found = page.evaluate(FIND_JS)
    counts = {k: len(v) for k, v in found.items() if k != "strokes"}

    def fail(msg):
        if placement_only and "viewport" not in msg:
            return  # the second width only adds what depends on width: popups placed off screen
        if msg not in seen:
            seen.add(msg)
            fails.append(msg)

    def warn(msg):
        if placement_only:
            return
        if msg not in seen:
            seen.add(msg)
            warns.append(msg)

    for d in found["dialogs"]:
        page.focus(sel(d["t"]))
        page.keyboard.press("Enter")
        page.wait_for_timeout(250)
        did = d["d"]
        s = st(did) if did else None
        if not s or not s["shown"]:
            fail(f"dialog @{w}: '{d['name']}' does not open a visible dialog with Enter")
            continue
        if not s["named"]:
            fail(f"dialog @{w}: dialog opened by '{d['name']}' has no aria-label/aria-labelledby")
        if not s["focusInside"]:
            fail(f"dialog @{w}: focus stays outside the dialog opened by '{d['name']}'")
        if s["modal"]:
            for _ in range(12):
                page.keyboard.press("Tab")
            if not st(did)["focusInside"]:
                fail(f"dialog @{w}: Tab leaves the modal opened by '{d['name']}' (focus is not kept inside)")
        else:
            warn(f"dialog @{w}: dialog opened by '{d['name']}' is not modal (aria-modal or showModal)")
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
        if st(did)["shown"]:
            fail(f"dialog @{w}: Escape does not close the dialog opened by '{d['name']}'")
        elif not st(d["t"])["focusIs"]:
            fail(f"dialog @{w}: focus does not return to '{d['name']}' after closing")

    for m in found["menus"]:
        page.focus(sel(m["t"]))
        page.keyboard.press("Enter")
        page.wait_for_timeout(200)
        if st(m["t"])["expanded"] != "true":
            page.keyboard.press("ArrowDown")
            page.wait_for_timeout(200)
        s_t = st(m["t"])
        if s_t["expanded"] != "true":
            fail(f"menu @{w}: '{m['name']}' does not open with Enter or ArrowDown (aria-expanded stays {s_t['expanded']})")
            continue
        if m["p"]:
            s = st(m["p"])
            if not s["shown"]:
                fail(f"menu @{w}: '{m['name']}' says expanded but its popup is hidden")
            elif not s["inView"]:
                fail(f"menu @{w}: popup of '{m['name']}' leaves the viewport {s['rect']} (flip/shift it)")
        a1 = page.evaluate(ACTIVE_JS)
        page.keyboard.press("ArrowDown")
        page.wait_for_timeout(100)
        if page.evaluate(ACTIVE_JS) == a1 and not page.evaluate(
                "id => !!document.querySelector(`[data-wg=\"${id}\"]`)?.getAttribute('aria-activedescendant')", m["t"]):
            fail(f"menu @{w}: ArrowDown does not move between the items of '{m['name']}'")
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        if st(m["t"])["expanded"] == "true":
            fail(f"menu @{w}: Escape does not close '{m['name']}'")
        elif not st(m["t"])["focusIs"]:
            fail(f"menu @{w}: focus does not return to '{m['name']}' after Escape")

    for t in found["tips"]:
        page.focus(sel(t["t"]))
        page.wait_for_timeout(700)
        s = st(t["tip"])
        if not s["shown"]:
            fail(f"tooltip @{w}: '{t['name']}' shows its tooltip on hover only, not on keyboard focus")
            continue
        if not s["inView"]:
            fail(f"tooltip @{w}: tooltip of '{t['name']}' leaves the viewport {s['rect']}")
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        if st(t["tip"])["shown"]:
            fail(f"tooltip @{w}: Escape does not hide the tooltip of '{t['name']}'")

    for t in found["toasts"]:
        live = page.evaluate("id => { const el = document.querySelector(`[data-wg=\"${id}\"]`);"
                             " return !!(el.closest('[aria-live], [role=status], [role=alert]') ||"
                             " el.querySelector('[aria-live], [role=status], [role=alert]')); }", t["t"])
        if not live:
            fail(f"toast @{w}: toast container has no aria-live / role=status region (screen readers never hear it)")

    for c in found["carousels"]:
        info = page.evaluate("""id => { const c = document.querySelector(`[data-wg="${id}"]`);
          const btns = [...c.querySelectorAll('button')].map(b => ({n: (b.getAttribute('aria-label') || b.innerText).trim()}));
          const slides = [...c.querySelectorAll('[aria-roledescription="slide"]')];
          return {btns, slides: slides.length, unnamed: slides.filter(s => !s.getAttribute('aria-label') && !s.getAttribute('aria-labelledby')).length}; }""", c["c"])
        if not info["slides"]:
            fail(f"carousel @{w}: '{c['name']}' has no aria-roledescription=slide items")
        elif info["unnamed"]:
            fail(f"carousel @{w}: {info['unnamed']} slide(s) in '{c['name']}' have no label (e.g. '2 of 5')")
        if any(not b["n"] for b in info["btns"]) or len(info["btns"]) < 2:
            fail(f"carousel @{w}: '{c['name']}' needs named previous/next buttons")
        snap = ("id => { const c = document.querySelector(`[data-wg=\"${id}\"]`); const t = c.querySelector('[data-track], .embla__container, ul, ol') || c;"
                " return getComputedStyle(t).transform + '|' + t.scrollLeft + '|' + c.scrollLeft + '|' +"
                " [...c.querySelectorAll('[aria-roledescription=\"slide\"]')].map(s => s.hidden || s.getAttribute('aria-hidden')).join(); }")
        before = page.evaluate(snap, c["c"])
        nxt = page.evaluate("id => { const c = document.querySelector(`[data-wg=\"${id}\"]`); const b = [...c.querySelectorAll('button')]"
                            ".find(b => /next|다음|→|›/i.test(b.getAttribute('aria-label') || b.innerText)); if (b) { b.click(); return true; } return false; }", c["c"])
        page.wait_for_timeout(600)
        if nxt and page.evaluate(snap, c["c"]) == before:
            fail(f"carousel @{w}: the next button of '{c['name']}' does not move the slides")
        c["auto"] = True
    if found["carousels"] and not placement_only:
        ctx = page.context.browser.new_context(viewport={"width": w, "height": 900}, reduced_motion="reduce")
        rp = ctx.new_page()
        rp.goto(page.url, wait_until="networkidle")
        rp.evaluate(FIND_JS)
        for c in found["carousels"]:
            snap = ("id => { const c = document.querySelector(`[data-wg=\"${id}\"]`); if (!c) return ''; const t = c.querySelector('[data-track], .embla__container, ul, ol') || c;"
                    " return getComputedStyle(t).transform + '|' + t.scrollLeft + '|' + [...c.querySelectorAll('[aria-roledescription=\"slide\"]')].map(s => s.hidden || s.getAttribute('aria-hidden')).join(); }")
            a = rp.evaluate(snap, c["c"])
            rp.wait_for_timeout(3500)
            if rp.evaluate(snap, c["c"]) != a:
                fail(f"carousel @{w}: '{c['name']}' keeps auto-advancing with prefers-reduced-motion")
            a = page.evaluate(snap, c["c"])
            page.wait_for_timeout(3500)
            moved = page.evaluate(snap, c["c"]) != a
            pause = page.evaluate("id => [...document.querySelector(`[data-wg=\"${id}\"]`).querySelectorAll('button')]"
                                  ".some(b => /pause|stop|일시정지|정지|멈춤/i.test(b.getAttribute('aria-label') || b.innerText))", c["c"])
            if moved and not pause:
                fail(f"carousel @{w}: '{c['name']}' auto-advances without a pause button")
        ctx.close()

    for s in found["sortables"]:
        ok = page.evaluate("""id => { const el = document.querySelector(`[data-wg="${id}"]`);
          const f = el.matches('[tabindex]:not([tabindex="-1"]), button, a[href]') || el.querySelector('[tabindex]:not([tabindex="-1"]), button');
          const d = el.getAttribute('aria-describedby') || (el.querySelector('[aria-describedby]') || {getAttribute: () => null}).getAttribute('aria-describedby');
          return {focus: !!f, help: !!(d && document.getElementById(d.split(' ')[0]))}; }""", s["s"])
        if not ok["focus"]:
            fail(f"sortable @{w}: '{s['name']}' can be dragged but not reached with the keyboard")
        elif not ok["help"]:
            fail(f"sortable @{w}: '{s['name']}' has no keyboard instructions (aria-describedby: Space to pick up, arrows to move)")

    for c in found["commands"]:
        count = ("() => [...document.querySelectorAll('[cmdk-item], [role=\"option\"]')]"
                 ".filter(o => { const r = o.getBoundingClientRect(); return r.height > 0 && !o.hidden; })")
        opts = page.evaluate(count + ".map(o => o.innerText.trim())")
        if len(opts) < 2:
            warn(f"command @{w}: fewer than two options visible before typing, filter not tested")
            continue
        page.focus(sel(c["i"]))
        word = opts[-1].split()[0][:4]
        page.keyboard.type(word)
        page.wait_for_timeout(300)
        after = page.evaluate(count + ".map(o => o.innerText.trim())")
        if len(after) >= len(opts):
            fail(f"command @{w}: typing '{word}' does not filter the options ({len(opts)} -> {len(after)})")
        sel_js = ("() => { const i = document.activeElement; return (i && i.getAttribute('aria-activedescendant')) ||"
                  " (document.querySelector('[cmdk-item][data-selected=\"true\"], [cmdk-item][aria-selected=\"true\"], [role=\"option\"][aria-selected=\"true\"]') || {}).innerText || ''; }")
        a = page.evaluate(sel_js)
        page.keyboard.press("ArrowDown")
        page.wait_for_timeout(100)
        if len(after) > 1 and page.evaluate(sel_js) == a:
            fail(f"command @{w}: ArrowDown does not move the active option (aria-activedescendant / aria-selected)")

    for c in found["charts"]:
        info = page.evaluate("""id => { const c = document.querySelector(`[data-wg="${id}"]`);
          const svg = c.tagName === 'svg' ? c : c.querySelector('svg');
          const named = !!(c.getAttribute('aria-label') || c.getAttribute('aria-labelledby') || (svg && (svg.getAttribute('aria-label') || svg.querySelector('title'))));
          const fig = c.closest('figure') || c.parentElement;
          const alt = !!(c.getAttribute('aria-describedby') || (svg && svg.getAttribute('aria-describedby')) || fig.querySelector('table, figcaption, details, [data-chart-summary]'));
          const cols = new Set(); if (svg) for (const e of svg.querySelectorAll('path, rect, circle, line'))
            for (const a of ['fill', 'stroke']) { const v = (e.getAttribute(a) || '').toLowerCase(); if (v && v !== 'none' && !/^#?f{3,6}$|white|transparent|currentcolor/.test(v)) cols.add(v); }
          return {named, alt, colors: cols.size}; }""", c["c"])
        if not info["named"]:
            fail(f"chart @{w}: a chart has no accessible name (aria-label or <title>)")
        if not info["alt"]:
            fail(f"chart @{w}: a chart has no text or table alternative (figcaption, table, details or aria-describedby)")
        if info["colors"] > 8:
            warn(f"chart @{w}: {info['colors']} colours in one chart (more than 8 series cannot be told apart)")

    for i in found["icons"]:
        if not i["named"]:
            fail(f"icon @{w}: icon-only control has no accessible name: {i['html']}")
    if len(set(found["strokes"])) > 1:
        warn(f"icon @{w}: icon stroke widths differ {sorted(set(found['strokes']))} (one icon set, one stroke)")
    return counts


def main():
    args = sys.argv[1:]

    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            v = args[i + 1]
            del args[i:i + 2]
            return v
        return default
    width = int(opt("--width", "1440"))
    axe_path = opt("--axe-path")
    no_axe = "--no-axe" in args
    args = [a for a in args if a != "--no-axe"]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    target = args[0]
    srv = None
    url = target
    if not target.startswith(("http://", "https://")):
        if not os.path.exists(target):
            print(__doc__)
            sys.exit(2)
        srv, url = serve(target)
    fails, warns, seen, counts = [], [], set(), {}
    axe = None if no_axe else find_axe(axe_path, target)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in ((width, 900), (390, 844)):
            page = browser.new_page(viewport={"width": w, "height": h})
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(300)
            c = check(page, w, fails, warns, seen, placement_only=(w != width))
            counts = counts or c
            if axe and w == width:
                page.reload(wait_until="networkidle")
                page.add_script_tag(path=axe)
                res = page.evaluate("async () => (await axe.run(document, {resultTypes: ['violations']})).violations"
                                    ".map(v => ({id: v.id, impact: v.impact, n: v.nodes.length, help: v.help}))")
                for v in res:
                    msg = f"axe: {v['id']} ({v['impact']}, {v['n']} node(s)): {v['help']}"
                    (fails if v["impact"] in ("critical", "serious") else warns).append(msg)
                counts["axe rules failed"] = len(res)
            page.close()
        browser.close()
    if srv:
        srv.shutdown()
    print("found: " + "  ".join(f"{k} {v}" for k, v in counts.items() if k != "axe rules failed") +
          (f"  axe {'ran' if axe else 'n/a (npm i -D axe-core)'}" if not no_axe else "  axe off"))
    for x in warns:
        print(f"[WARN] {x}")
    for x in fails:
        print(f"[FAIL] {x}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
