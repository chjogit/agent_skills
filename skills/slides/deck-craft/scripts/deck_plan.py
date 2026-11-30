#!/usr/bin/env python3
"""Check a ghost deck (deck.md) before any slide is designed.

Usage: python deck_plan.py deck.md [--sources sources.md]
deck.md: front matter (audience, ask, mode business|academic|talk, density speaking|reading, minutes),
a '지배 메시지:' / 'Governing:' line, '# 섹션: name' headings, '## N. action title' slides with
'- layout:', '- exhibit:', optional '- relation:' lines and bullets; '# 부록' / '# Appendix' starts the
appendix; '# 근거' / '# Sources' holds '- [S1] source | locator | high|medium|low|unverified | reason'.
Prints the title chain (ghost deck test), then FAIL/WARN lines. Exit 0 = pass, 1 = fail, 2 = usage.
"""
import re, sys

LAYOUTS = {"cover", "exec-summary", "section", "chart-focus", "chart-notes", "big-number", "three-stat",
           "two-column-compare", "table", "timeline", "process-flow", "matrix-2x2", "quote", "image-caption",
           "ask", "conclusions", "references", "appendix"}
EXEMPT = {"cover", "section", "references", "appendix"}
FIT = {  # relation -> exhibits that show it
    "comparison": {"bar", "column", "table", "big-number", "three-stat"},
    "trend": {"line", "column", "area", "big-number"},
    "composition": {"stacked-bar", "pie", "treemap", "table"},
    "bridge": {"waterfall"},
    "distribution": {"histogram", "box", "dot"},
    "correlation": {"scatter", "bubble"},
    "flow": {"process", "timeline", "gantt", "none"},
    "ranking": {"bar", "table"},
    "framework": {"matrix", "table", "none"},
    "single-number": {"big-number", "three-stat"},
}
DENSITY = {"speaking": (3, 30), "reading": (8, 90)}
CONF = {"high", "medium", "low", "unverified"}
NUM = re.compile(r"(?<![\w\[])\d[\d,.]*\s*(?:%|퍼센트|배|억|만|천|원|명|개|곳|건|달러|\$|x|K|M|B|분|시간|개월|년|점|p)?")
REF = re.compile(r"\[(S\d+)\]")
THANKS = re.compile(r"감사합니다|고맙습니다|thank(s| you)|q\s*&\s*a|질문|questions\??$", re.I)
KR_END = re.compile(r"(다|요|음|함|됨|임|짐|님|까|죠|오|자)[.!?]?\s*(\[S\d+\]\s*)*$")


def words(s):
    return len(re.sub(r"\[S\d+\]", "", s).split())


def is_claim(title):
    t = REF.sub("", title).strip()
    if re.search(r"[가-힣]", t):
        return bool(KR_END.search(t))
    return len(t.split()) >= 5


def parse(text):
    meta, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        body = text[m.end():]
    gov = re.search(r"(?im)^(?:지배\s*메시지|governing(?:\s+thought)?)\s*:\s*(.+)$", body)
    slides, sections, sources, part, section = [], [], {}, "main", None
    for raw in body.splitlines():
        line = raw.rstrip()
        h1 = re.match(r"^#\s+(.+)$", line)
        if h1:
            head = h1.group(1).strip()
            if re.match(r"(근거|sources?)\b", head, re.I):
                part = "sources"
            elif re.match(r"(부록|appendix)\b", head, re.I):
                part = "appendix"
            else:
                part = "main"
                section = re.sub(r"^(섹션|section)\s*:\s*", "", head, flags=re.I)
                sections.append(section)
            continue
        if part == "sources":
            s = re.match(r"^\s*[-*]\s*\[(S\d+)\]\s*(.*)$", line)
            if s:
                sources[s.group(1)] = [c.strip() for c in s.group(2).split("|")]
            continue
        h2 = re.match(r"^##\s+(?:\d+[.)]\s*)?(.+)$", line)
        if h2:
            slides.append({"title": h2.group(1).strip(), "section": section, "appendix": part == "appendix",
                           "fields": {}, "bullets": [], "line": None})
            continue
        if slides:
            f = re.match(r"^\s*[-*]\s*(layout|exhibit|relation|items)\s*:\s*(.+)$", line, re.I)
            if f:
                slides[-1]["fields"][f.group(1).lower()] = f.group(2).strip().lower()
            elif re.match(r"^\s*[-*]\s+\S", line):
                slides[-1]["bullets"].append(re.sub(r"^\s*[-*]\s+", "", line))
    return meta, (gov.group(1).strip() if gov else ""), slides, sections, sources


def main():
    args = sys.argv[1:]
    src_file = None
    if "--sources" in args:
        i = args.index("--sources"); src_file = args[i + 1]; del args[i:i + 2]
    if len(args) != 1:
        print(__doc__); sys.exit(2)
    meta, gov, slides, sections, sources = parse(open(args[0], encoding="utf-8").read())
    if src_file:
        sources.update(parse("# 근거\n" + open(src_file, encoding="utf-8").read())[4])
    fails, warns = [], []
    for k in ("audience", "ask", "mode", "density"):
        if not meta.get(k):
            fails.append(f"front matter: no '{k}:'")
    mode, density = meta.get("mode", ""), meta.get("density", "")
    if mode and mode not in ("business", "academic", "talk"):
        fails.append(f"mode '{mode}': use business, academic or talk")
    if density and density not in DENSITY:
        fails.append(f"density '{density}': use speaking or reading")
    if not gov:
        fails.append("no governing message ('지배 메시지: one sentence answer')")
    if not slides:
        fails.append("no slides ('## 1. action title')")
    # sources themselves
    for sid, cols in sources.items():
        if len(cols) < 3 or not cols[1] or cols[2].lower() not in CONF:
            fails.append(f"[{sid}] needs 'source | locator | high|medium|low|unverified | reason'")
        elif re.fullmatch(r"(회사|내부|사내)?\s*(자료|데이터|data)|user input|derived|-", cols[1], re.I):
            fails.append(f"[{sid}] locator '{cols[1]}' does not say where (page, sheet and cells, row, URL section)")
    main_slides = [s for s in slides if not s["appendix"]]
    titles = []
    max_b, max_w = DENSITY.get(density, (8, 90))
    if mode == "academic":
        max_w = min(max_w, 40)
    for n, s in enumerate(slides, 1):
        lay = s["fields"].get("layout", "")
        ex = s["fields"].get("exhibit", "")
        rel = s["fields"].get("relation", "")
        where = f"slide {n} '{s['title'][:40]}'"
        titles.append(s["title"])
        exempt = lay in EXEMPT or s["appendix"]
        if not lay:
            fails.append(f"{where}: no '- layout:'")
        elif lay not in LAYOUTS:
            fails.append(f"{where}: layout '{lay}' is not in the list ({', '.join(sorted(LAYOUTS))})")
        if not exempt:
            if not is_claim(s["title"]):
                fails.append(f"{where}: topic label, not a claim: write the takeaway as a sentence")
            t = REF.sub("", s["title"]).strip()
            if (re.search(r"[가-힣]", t) and len(t) > 60) or (not re.search(r"[가-힣]", t) and len(t.split()) > 15):
                warns.append(f"{where}: title runs past two lines")
            if not ex:
                fails.append(f"{where}: no '- exhibit:' (the one picture that proves the title, or 'none')")
            if rel and ex and rel in FIT and ex not in FIT[rel]:
                warns.append(f"{where}: exhibit '{ex}' does not show '{rel}' (use {', '.join(sorted(FIT[rel]))})")
            if ex == "pie" and int(s["fields"].get("items", "0") or 0) > 5:
                fails.append(f"{where}: pie with {s['fields']['items']} slices: use a sorted bar")
            if len(s["bullets"]) > max_b:
                fails.append(f"{where}: {len(s['bullets'])} bullets, {density or 'this'} deck allows {max_b}: split the slide")
            nw = sum(words(b) for b in s["bullets"])
            if nw > max_w:
                fails.append(f"{where}: {nw} words of body, limit {max_w}: split or move detail to the appendix")
        # numbers need sources
        slide_refs = set(REF.findall(" ".join([s["title"]] + s["bullets"])))
        for text in [s["title"]] + s["bullets"]:
            clean = re.sub(r"^\s*\d+[.)]\s", "", text)
            if NUM.search(REF.sub("", clean)) and not REF.search(text) and lay not in ("cover", "references"):
                fails.append(f"{where}: number without a source: '{text[:50]}' (add [S#])")
        for sid in slide_refs:
            if sid not in sources:
                fails.append(f"{where}: [{sid}] is not in the sources")
                continue
            conf = (sources[sid][2].lower() if len(sources[sid]) > 2 else "")
            if conf == "unverified":
                fails.append(f"{where}: [{sid}] is unverified: leave it out")
            if conf == "low" and sid in REF.findall(s["title"]):
                fails.append(f"{where}: [{sid}] is low confidence: not in a title, only as a limitation")
    seen = {}
    for n, t in enumerate(titles, 1):
        k = REF.sub("", t).strip().lower()
        if k in seen:
            fails.append(f"slide {n}: same title as slide {seen[k]}")
        seen.setdefault(k, n)
    if main_slides:
        lays = [s["fields"].get("layout", "") for s in main_slides]
        last = main_slides[-1]
        if THANKS.search(last["title"]):
            fails.append(f"last slide '{last['title']}': end on the {'ask' if mode == 'business' else 'conclusions'}, not thanks or Q&A")
        if mode == "business":
            if "exec-summary" not in lays[:2]:
                fails.append("business deck: no exec-summary in the first two slides (answer first)")
            if lays[-1] != "ask":
                fails.append("business deck: the last slide is not the ask (layout: ask)")
        if mode == "academic":
            body = [l for l in lays if l != "references"]
            if body and body[-1] != "conclusions":
                fails.append("academic deck: the last slide before references is not conclusions")
            if "references" not in [s["fields"].get("layout") for s in slides]:
                fails.append("academic deck: no references slide")
        real = [x for x in sections if x]
        if real and not 2 <= len(real) <= 5:
            warns.append(f"{len(real)} sections: 2-5 reasons under the answer read best")
        if len(main_slides) > 15 and "section" not in lays:
            warns.append(f"{len(main_slides)} slides and no section divider")
        mins = meta.get("minutes")
        if mins and density == "speaking" and mins.isdigit() and len(main_slides) > int(mins) * 1.5:
            warns.append(f"{len(main_slides)} slides for {mins} minutes")
    print("ghost deck (titles only):")
    if gov:
        print(f"  answer: {gov}")
    for n, s in enumerate(slides, 1):
        print(f"  {n:>2}. {'(appendix) ' if s['appendix'] else ''}{REF.sub('', s['title']).strip()}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"slides: {len(main_slides)} (+{len(slides) - len(main_slides)} appendix), sources: {len(sources)}, "
          f"mode {mode or '?'}/{density or '?'}  result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
