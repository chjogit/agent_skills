#!/usr/bin/env python3
"""Check a page's forms and primary path the way a user meets them (Playwright, headless Chromium).

Usage: python ux_flow.py <index.html | URL> [--max-fields 5] [--width 390]
Per <form> (or the page, if it has inputs but no form):
FAIL
  label          a field with no visible or programmatic label (placeholder alone disappears while typing)
  submit         no submit control, or one with no readable name
  focus          a field or button shows no visible change when it receives keyboard focus
  keyboard       Tab order never reaches the submit control
  fields         more visible fields than --max-fields
WARN
  submit-text    vague action text ("제출", "확인", "Submit", "OK", "Send"): say what happens ("문의 보내기")
  feedback       no status region (role=status / aria-live / <output>) to say what happened after submitting
  consent        one checkbox bundles several agreements ("모두 동의", "and", ",")
  autocomplete   email / tel / name fields without autocomplete
  hint           a help text near a field that is not linked with aria-describedby
  tap            fields or buttons under 44px tall at --width
Exit 0 = no FAIL, 1 = FAIL.
"""
import os, re, sys

VAGUE = re.compile(r"^\s*(제출|확인|전송|보내기|submit|ok|send|go|다음)\s*$", re.I)

COLLECT = r"""() => {
  const vis = (el) => { const r = el.getBoundingClientRect(), cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const name = (el) => {
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label').trim();
    const by = el.getAttribute('aria-labelledby'); if (by) return by.split(/\s+/).map(i => document.getElementById(i)?.textContent || '').join(' ').trim();
    if (el.id) { const l = document.querySelector(`label[for="${CSS.escape(el.id)}"]`); if (l) return l.textContent.trim(); }
    const wrap = el.closest('label'); if (wrap) return wrap.textContent.trim();
    if (el.title) return el.title.trim();
    return '';
  };
  const groups = [...document.querySelectorAll('form')];
  if (!groups.length && document.querySelector('input,select,textarea')) groups.push(document.body);
  return groups.map((g, gi) => {
    g.setAttribute('data-uxf', gi);
    const fields = [...g.querySelectorAll('input,select,textarea')].filter(el => !['hidden','submit','button','reset','image'].includes(el.type) && vis(el));
    const buttons = [...g.querySelectorAll('button,input[type=submit],input[type=button]')].filter(vis);
    const submit = buttons.find(b => (b.type || 'submit') === 'submit') || null;
    if (submit) submit.setAttribute('data-uxf-submit', gi);
    fields.forEach((f, i) => f.setAttribute('data-uxf-field', `${gi}-${i}`));
    const hints = [...g.querySelectorAll('.hint, .help, small, [class*=hint], [class*=help]')].filter(vis);
    return {
      fields: fields.map(f => ({ id: `${gi}-${i = fields.indexOf(f)}`, type: f.type || f.tagName.toLowerCase(), label: name(f), placeholder: f.placeholder || '',
        autocomplete: f.getAttribute('autocomplete') || '', describedby: f.getAttribute('aria-describedby') || '',
        h: f.getBoundingClientRect().height, checkboxText: f.type === 'checkbox' ? (name(f) || f.parentElement.textContent).trim() : '' })),
      submit: submit ? { text: (submit.innerText || submit.value || submit.getAttribute('aria-label') || '').trim(), h: submit.getBoundingClientRect().height } : null,
      buttons: buttons.map(b => ({ text: (b.innerText || b.value || '').trim(), h: b.getBoundingClientRect().height })),
      status: !!(g.querySelector('[role=status],[role=alert],[aria-live],output') || document.querySelector('[role=status],[aria-live]')),
      hints: hints.map(h => ({ id: h.id, text: h.textContent.trim().slice(0, 30) })),
    };
  });
}"""

FOCUS_DIFF = r"""(sel) => {
  const el = document.querySelector(sel); if (!el) return null;
  const pick = () => { const c = getComputedStyle(el); return [c.outlineStyle, c.outlineWidth, c.outlineColor, c.boxShadow, c.borderColor, c.backgroundColor].join('|'); };
  el.blur(); const a = pick();
  return a;
}"""


def main():
    args = sys.argv[1:]
    opt = {"--max-fields": 5, "--width": 390}
    for k in opt:
        if k in args:
            i = args.index(k); opt[k] = int(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    url = args[0] if "://" in args[0] else "file://" + os.path.abspath(args[0])
    fails, warns = [], []
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": opt["--width"], "height": 844})
        pg.goto(url)
        pg.wait_for_timeout(300)
        groups = pg.evaluate(COLLECT)
        if not groups:
            print("no forms or fields on this page")
        for gi, g in enumerate(groups):
            tag = f"form {gi + 1}"
            fields = g["fields"]
            print(f"{tag}: {len(fields)} field(s), submit: {g['submit']['text'] if g['submit'] else 'none'!r}, status region: {'yes' if g['status'] else 'no'}")
            if len(fields) > opt["--max-fields"]:
                fails.append(f"fields: {tag} asks {len(fields)} things (max {opt['--max-fields']}); keep what the next step needs")
            for f in fields:
                if not f["label"]:
                    fails.append(f"label: {tag} field '{f['placeholder'] or f['type']}' has no label" + (" (placeholder only)" if f["placeholder"] else ""))
                if f["type"] in ("email", "tel") or re.search(r"이름|성$|name|전화|phone|메일|email", f["label"] + f["placeholder"], re.I):
                    if not f["autocomplete"] and f["type"] not in ("checkbox", "radio"):
                        warns.append(f"autocomplete: {tag} '{f['label'] or f['placeholder']}' has no autocomplete")
                if f["checkboxText"] and re.search(r"모두\s*동의|전체\s*동의|,.*동의|and .*agree|agree to all", f["checkboxText"], re.I):
                    warns.append(f"consent: {tag} one checkbox bundles agreements: '{f['checkboxText'][:40]}'")
                if f["h"] and f["h"] < 44 and f["type"] not in ("checkbox", "radio"):
                    warns.append(f"tap: {tag} field '{f['label'] or f['placeholder'] or f['type']}' is {f['h']:.0f}px tall")
            if not g["submit"]:
                fails.append(f"submit: {tag} has no submit control")
            else:
                if not g["submit"]["text"]:
                    fails.append(f"submit: {tag} submit control has no readable name")
                elif VAGUE.match(g["submit"]["text"]):
                    warns.append(f"submit-text: {tag} '{g['submit']['text']}' does not say what happens")
                if g["submit"]["h"] < 44:
                    warns.append(f"tap: {tag} submit is {g['submit']['h']:.0f}px tall")
            if not g["status"]:
                warns.append(f"feedback: {tag} has no status region to say what happened after submitting")
            linked = {d for f in fields for d in f["describedby"].split()}
            for h in g["hints"]:
                if not h["id"] or h["id"] not in linked:
                    warns.append(f"hint: {tag} help text '{h['text']}' is not linked with aria-describedby")
            # keyboard: focus visibility and reaching submit
            sels = [f"[data-uxf-field='{f['id']}']" for f in fields] + ([f"[data-uxf-submit='{gi}']"] if g["submit"] else [])
            for sel in sels:
                before = pg.evaluate(FOCUS_DIFF, sel)
                pg.focus(sel)
                pg.evaluate("() => {}")
                after = pg.evaluate("(sel) => { const c = getComputedStyle(document.querySelector(sel)); return [c.outlineStyle, c.outlineWidth, c.outlineColor, c.boxShadow, c.borderColor, c.backgroundColor].join('|'); }", sel)
                if before == after:
                    fails.append(f"focus: {tag} {sel.split('=')[0][1:]} shows no visible focus change")
                    break
            if g["submit"]:
                pg.evaluate("() => document.activeElement && document.activeElement.blur()")
                pg.focus(f"[data-uxf-field='{fields[0]['id']}']" if fields else "body")
                reached = False
                for _ in range(len(fields) + len(g["buttons"]) + 6):
                    pg.keyboard.press("Tab")
                    if pg.evaluate(f"document.activeElement && document.activeElement.matches(\"[data-uxf-submit='{gi}']\")"):
                        reached = True
                        break
                if not reached:
                    fails.append(f"keyboard: {tag} Tab never reaches the submit control")
        b.close()
    for w in dict.fromkeys(warns):
        print(f"[WARN] {w}")
    for f in dict.fromkeys(fails):
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(set(fails))} fail, {len(set(warns))} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
