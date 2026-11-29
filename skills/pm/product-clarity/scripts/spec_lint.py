#!/usr/bin/env python3
"""Lint a product spec / plan (markdown) for clarity before anyone builds it.

Usage: python spec_lint.py <spec.md> [--max-scope 5]
Sections are found by heading keywords (Korean or English):
  성공 지표 | success metric      하는 것 | 범위 | scope | in scope
  하지 않는 것 | non-goals | out of scope      완료 조건 | acceptance | done when
FAIL
  metric      no success-metric section, more than one metric, or the metric has no number (from -> to, or a target)
  non-goals   no non-goals section, or it is empty
  acceptance  no acceptance section, or an item that cannot be checked (needs a command, test path, number, file or
              an observable result in quotes)
  vague       vague words inside acceptance items ("잘", "최대한", "빠르게", "완성도 높게", "직관적", "easy", "fast"...)
WARN
  scope       more than --max-scope items in scope
  vague       vague words elsewhere in the spec
  someday     "나중에", "추후", "if time", "nice to have" inside scope (move them to non-goals)
Exit 0 = no FAIL, 1 = FAIL.
"""
import re, sys

SECTIONS = {
    "metric": r"성공\s*지표|지표|success\s*metric|metric|KPI",
    "scope": r"하는\s*것|범위|scope|in\s*scope|기능",
    "nongoals": r"하지\s*않는\s*것|안\s*하는\s*것|non-?goals?|out\s*of\s*scope|제외",
    "accept": r"완료\s*조건|수용\s*기준|acceptance|done\s*when|완료\s*기준",
}
VAGUE = r"잘\s|최대한|빠르게|빨리|완성도\s*높|직관적|깔끔하게|좋게|편리하게|적절히|등등|easy|fast|intuitive|user[- ]friendly|seamless|robust|as soon as possible|asap"
CHECKABLE = r"`[^`]+`|\d|tests?/|\.py|\.ts|\.md|\.json|exit\s*0|\"[^\"]+\"|“[^”]+”|'[^']+'|표시|보인다|나온다|성공|실패|거부"
SOMEDAY = r"나중에|추후|언젠가|여유가 되면|if time|nice to have|someday|later"


def split_sections(text):
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)", line)
        if m:
            if cur:
                out.setdefault(cur, []).extend(buf)
            cur, buf = None, []
            for key, rx in SECTIONS.items():
                if key == "scope" and re.search(SECTIONS["nongoals"], m.group(1), re.I):
                    continue
                if re.search(rx, m.group(1), re.I):
                    cur = key
                    break
            continue
        buf.append(line)
    if cur:
        out.setdefault(cur, []).extend(buf)
    return out


def items(lines):
    return [re.sub(r"^\s*(?:[-*+]|\d+[.)])\s*(\[[ xX]\]\s*)?", "", l).strip() for l in lines if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", l)]


def main():
    args = sys.argv[1:]
    max_scope = 5
    if "--max-scope" in args:
        i = args.index("--max-scope"); max_scope = int(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    text = open(args[0], encoding="utf-8").read()
    sec = split_sections(text)
    fails, warns = [], []

    metric = [l.strip() for l in sec.get("metric", []) if l.strip()]
    if not metric:
        fails.append("metric: no success-metric section (one number that says this worked)")
    else:
        lines = items(sec["metric"]) or metric
        if len(lines) > 1:
            fails.append(f"metric: {len(lines)} metrics; pick one and move the rest to guardrails")
        if not re.search(r"\d", " ".join(lines)):
            fails.append(f"metric: '{lines[0][:50]}' has no number (from → to, or a target)")
    ng = items(sec.get("nongoals", []))
    if "nongoals" not in sec:
        fails.append("non-goals: no '하지 않는 것' section; say what this will not do")
    elif not ng:
        fails.append("non-goals: section is empty")
    acc = items(sec.get("accept", []))
    if not acc:
        fails.append("acceptance: no acceptance criteria (write them before building)")
    for a in acc:
        if not re.search(CHECKABLE, a):
            fails.append(f"acceptance: '{a[:50]}' cannot be checked (add a command, test, number, file or observable result)")
        v = re.findall(VAGUE, a + " ", re.I)
        if v:
            fails.append(f"vague: '{a[:40]}' uses {sorted(set(x.strip() for x in v))}")
    sc = items(sec.get("scope", []))
    if len(sc) > max_scope:
        warns.append(f"scope: {len(sc)} items in scope (max {max_scope}); ship a smaller complete thing")
    for s in sc:
        if re.search(SOMEDAY, s, re.I):
            warns.append(f"someday: '{s[:40]}' is in scope but reads like later; move it to non-goals")
    rest = "\n".join(l for k, v in sec.items() if k != "accept" for l in v)
    head = text.split("\n#", 1)[0]
    vague_rest = sorted(set(x.strip() for x in re.findall(VAGUE, rest + "\n" + head + " ", re.I)))
    if vague_rest:
        warns.append(f"vague: {vague_rest} elsewhere in the spec")
    if not sec:
        fails.append("no recognised sections (성공 지표 / 하는 것 / 하지 않는 것 / 완료 조건)")
    print(f"sections: {', '.join(sec) or 'none'}  scope items: {len(sc)}  non-goals: {len(ng)}  acceptance: {len(acc)}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
