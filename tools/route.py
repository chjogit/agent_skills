#!/usr/bin/env python3
"""Turn a request into skills and the exact commands to run, without reading every SKILL.md.

Usage:
  python tools/route.py "로고 시안 뽑고 판매 페이지 카피도 다듬어 줘"   split the request, pick a skill per part
  python tools/route.py "..." --json                                   same, as JSON (what the MCP server returns)
  python tools/route.py --skill logo-design-studio                    one skill: rules, steps, commands
  python tools/route.py --list                                         every skill with its one-line use
  python tools/route.py --test                                         check tools/route_cases.json (CI runs this)
How it decides (deterministic, no model call):
  1. the request is split into parts on numbered items, new lines, '그리고', '하고 나서', ' and then ', ';'
  2. each part is scored against every skill's name + description + tools/route_aliases.json: words that match (Korean words by
     shared prefix of 2+ syllables, so 로고를 matches 로고) count by how rare they are across skills
  3. the best skill per part is kept if it scores at least --min (default 3.0, about one word only that skill
     has); others are listed as alternatives
     (each typed word that is in the skill's alias list adds 0.25, which settles ties; an alias phrase with a space,
     such as '편집 화면', adds 3 per word when the request contains it, so the phrase beats its single words)
  4. the chosen skill's commands come from its SKILL.md '검사' code block, with paths made repo-relative
Exit 0 = at least one part routed, 1 = nothing matched, 2 = usage.
"""
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
WORD = re.compile(r"[가-힣]{2,}|[A-Za-z][A-Za-z0-9+#.-]{1,}")
STOP = {"사용", "때", "만들거나", "고칠", "한다", "있으면", "그리고", "the", "and", "for", "with", "when", "use",
        "해줘", "해", "줘", "주세요", "하세요", "이걸", "이거", "그거", "좀", "검사한다", "있는지", "py", "scripts",
        "만들", "만들어", "알려", "다듬어", "그려", "골라", "줄여", "맞춰", "바꿔", "고쳐", "봐", "해봐", "만드는", "만들고"}
SPLIT = re.compile(r"\n+|(?:^|\s)\d+[.)]\s|;|그리고|하고 나서|한 다음|한 뒤에?|\band then\b|\bthen\b", re.I)
PARTICLE = re.compile(r"(을|를|이|가|은|는|에|에서|으로|로|와|과|도|만|의|하고|해서|하기|하는|해)$")
VERB = re.compile(r"(해\s?줘|해\s?주세요|아줘|어줘|줘|주세요|하세요|해요|합니다|할래|싶어|싶다)$")
ALIASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "route_aliases.json")


def words(text):
    out = []
    for w in WORD.findall(text):
        w = w.lower()
        if re.match(r"[가-힣]", w):
            w = PARTICLE.sub("", VERB.sub("", w))
        if len(w) >= 2 and w not in STOP:
            out.append(w)
    return out


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M)) if m else {}
    return meta, text[m.end():] if m else text


def section(body, key):
    m = re.search(rf"^#{{1,4}} [^\n]*{key}[^\n]*\n(.*?)(?=^#{{1,3}} |\Z)", body, re.S | re.M)
    return m.group(1) if m else ""


def commands(body, rel):
    """Commands from the '검사' code block, one entry per command (continuation lines joined)."""
    out = []
    for block in re.findall(r"```(?:bash|sh|console)?\n(.*?)```", section(body, "검사"), re.S):
        for line in block.splitlines():
            if not line.strip():
                continue
            if line[:1].isspace() and out:
                out[-1]["cmd"] += " " + line.strip()
                continue
            cmd, _, note = line.partition("  #")
            cmd = cmd.strip().replace("<skill>/", "")
            cmd = re.sub(r"(?<![\w/])scripts/", f"{rel}/scripts/", cmd)
            out.append({"cmd": cmd, "note": note.strip(" #")})
    return out


def load():
    aliases = json.load(open(ALIASES, encoding="utf-8")) if os.path.exists(ALIASES) else {}
    skills = []
    for cat in sorted(os.listdir(SKILLS)):
        for name in sorted(os.listdir(os.path.join(SKILLS, cat))) if os.path.isdir(os.path.join(SKILLS, cat)) else []:
            path = os.path.join(SKILLS, cat, name, "SKILL.md")
            if not os.path.exists(path):
                continue
            meta, body = frontmatter(open(path, encoding="utf-8").read())
            rel = f"skills/{cat}/{name}"
            fixed = re.search(r"\*\*고정할 것(?:\*\*:|[^*]*:\*\*)\s*(.+)", body)
            steps = re.findall(r"^\d+\.\s+\*\*([^*]+)\*\*", section(body, "절차"), re.M)
            skills.append({"name": name, "path": rel, "description": meta.get("description", ""),
                           "fixed": fixed.group(1).strip() if fixed else "", "steps": steps,
                           "commands": commands(body, rel),
                           "words": set(words(name.replace("-", " ") + " " + meta.get("description", "")))
                           | {a.lower() for a in aliases.get(name, [])},
                           "aliases": {a.lower() for a in aliases.get(name, [])}})
    return skills


def match(q, w):
    if q == w:
        return 1.0
    if re.match(r"[가-힣]", q) and len(q) >= 2 and (w.startswith(q) or q.startswith(w)) and min(len(q), len(w)) >= 2:
        return 0.8
    return 1.0 if len(q) >= 4 and (w.startswith(q) or q.startswith(w)) else 0.0


def score(part, skills):
    n = len(skills)
    df = {}
    for s in skills:
        for w in s["words"]:
            df[w] = df.get(w, 0) + 1
    qs = set(words(part))
    ranked = []
    for s in skills:
        total, hits = 0.0, []
        for q in qs:
            best = max(((match(q, w), w) for w in s["words"]), default=(0, ""))
            if best[0]:
                total += best[0] * math.log(1 + n / df[best[1]])
                total += 0.25 if q in s["aliases"] else 0  # tie-break: a word people type for this skill
                hits.append(q)
        if s["name"].replace("-", " ") in part.lower() or s["name"] in part:
            total += 5
        for ph in s["aliases"]:
            if " " in ph and ph in part.lower():  # a typed phrase ('편집 화면') outweighs its single words
                total += 3 * len(ph.split()); hits.append(ph)
        ranked.append((round(total, 2), s, sorted(hits)))
    ranked.sort(key=lambda r: -r[0])
    return ranked


def split(prompt):
    parts = [p.strip(" ,.") for p in SPLIT.split(prompt) if p and p.strip(" ,.")]
    return parts or [prompt]


def route(prompt, min_score=3.0):
    skills = load()
    plan = []
    for part in split(prompt):
        ranked = score(part, skills)
        top, s, hits = ranked[0]
        entry = {"part": part, "skill": None, "score": top, "matched": hits,
                 "alternatives": [{"skill": r[1]["name"], "score": r[0]} for r in ranked[1:3] if r[0] >= min_score]}
        if top >= min_score:
            entry.update({"skill": s["name"], "path": s["path"], "fixed": s["fixed"], "steps": s["steps"],
                          "commands": s["commands"]})
        plan.append(entry)
    return plan


def show_skill(s):
    print(f"{s['name']}  ({s['path']}/SKILL.md)")
    if s["fixed"]:
        print(f"  고정할 것: {s['fixed']}")
    for i, st in enumerate(s["steps"], 1):
        print(f"  {i}. {st}")
    for c in s["commands"]:
        print(f"  $ {c['cmd']}" + (f"    # {c['note']}" if c["note"] else ""))


def main():
    args = sys.argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    min_score = 3.0
    if "--min" in args:
        i = args.index("--min")
        min_score = float(args[i + 1])
        del args[i:i + 2]
    if args[:1] == ["--test"]:
        cases = json.load(open(os.path.join(os.path.dirname(ALIASES), "route_cases.json"), encoding="utf-8"))
        bad = 0
        for text, want in cases:
            got = route(text, min_score)[0]["skill"]
            bad += got != want
            print(f"[{'PASS' if got == want else 'FAIL'}] {text} -> {got}" + ("" if got == want else f" (want {want})"))
        print(f"{len(cases)} cases, {bad} wrong")
        sys.exit(1 if bad else 0)
    if args[:1] == ["--list"]:
        for s in load():
            print(f"{s['name']:32} {s['description'][:90]}")
        return
    if args[:1] == ["--skill"] and len(args) == 2:
        found = [s for s in load() if s["name"] == args[1]]
        if not found:
            print(f"no skill '{args[1]}' (see --list)")
            sys.exit(1)
        print(json.dumps({k: v for k, v in found[0].items() if k not in ("words", "aliases")}, ensure_ascii=False, indent=1)
              if as_json else "", end="")
        if not as_json:
            show_skill(found[0])
        return
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    plan = route(args[0], min_score)
    if as_json:
        print(json.dumps(plan, ensure_ascii=False, indent=1))
    else:
        for i, p in enumerate(plan, 1):
            print(f"[{i}] {p['part']}")
            if not p["skill"]:
                print(f"  no skill matched (best score {p['score']}): do it without a skill or name one")
                continue
            print(f"  → {p['skill']}  score {p['score']}  matched {', '.join(p['matched'])}")
            if p["alternatives"]:
                print("    also: " + ", ".join(f"{a['skill']} {a['score']}" for a in p["alternatives"]))
            print(f"  고정할 것: {p['fixed']}")
            for c in p["commands"]:
                print(f"  $ {c['cmd']}" + (f"    # {c['note']}" if c["note"] else ""))
    sys.exit(0 if any(p["skill"] for p in plan) else 1)


if __name__ == "__main__":
    main()
