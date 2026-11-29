#!/usr/bin/env python3
"""Check that every skill follows the shared SKILL.md format.

Usage: python tools/skill_lint.py [skills_root] [--only name ...]
Per skills/<category>/<skill>/SKILL.md:
  FAIL  frontmatter name differs from the folder name, or description is missing
  FAIL  description has no Korean (설명은 한국어로)
  FAIL  no '고정할 것' or no '변수로 둘 것'
  FAIL  no heading containing '의도 이탈' (스킬의 일은 의도에서 벗어난 것을 없애는 데까지)
  FAIL  that section never says how the deliverable is opened as received ('받는 그대로')
  FAIL  no heading containing '검사' followed by a markdown table
  FAIL  a file in scripts/ is never mentioned in SKILL.md, or SKILL.md names scripts/x that does not exist
  WARN  description carries an English sentence next to the Korean one
  WARN  examples/compare.json or README.md is missing
Exit 0 = no FAIL, 1 = at least one FAIL.
"""
import os
import re
import sys

HANGUL = re.compile(r"[가-힣]")
EN_SENTENCE = re.compile(r"(?:^|[.!?]\s)[A-Z][a-z]+(?:\s+[A-Za-z,'-]+){4,}[.!?]?")
SCRIPT_REF = re.compile(r"scripts/([\w.-]+\.(?:py|sh|mjs|js))")
SCRIPT_EXT = (".py", ".sh", ".mjs", ".js")
HELPER_PREFIX = ("_",)


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    meta = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M))
    return meta, text[m.end():]


def sections(body):
    """Split the body into (heading, text) pairs on #-headings outside code fences."""
    out, head, buf, fence = [], "", [], False
    for line in body.splitlines():
        if line.startswith("```"):
            fence = not fence
        if not fence and re.match(r"#{1,4} ", line):
            out.append((head, "\n".join(buf)))
            head, buf = line.lstrip("#").strip(), []
        else:
            buf.append(line)
    out.append((head, "\n".join(buf)))
    return out


def has_table(text):
    return re.search(r"^\|.+\|\s*\n\|[\s:|-]+\|", text, re.M) is not None


def lint_skill(skill_dir):
    fails, warns = [], []
    text = open(os.path.join(skill_dir, "SKILL.md"), encoding="utf-8").read()
    meta, body = frontmatter(text)
    name = os.path.basename(skill_dir)
    desc = meta.get("description", "")
    if meta.get("name") != name:
        fails.append(f"frontmatter name '{meta.get('name')}' != folder '{name}'")
    if not desc:
        fails.append("description missing")
    elif not HANGUL.search(desc):
        fails.append("description has no Korean")
    elif EN_SENTENCE.search(desc):
        warns.append("description carries an English sentence")
    for word in ("고정할 것", "변수로 둘 것"):
        if word not in body:
            fails.append(f"no '{word}'")
    secs = sections(body)
    intent = [t for h, t in secs if "의도 이탈" in h]
    if not intent:
        fails.append("no '의도 이탈' section")
    elif not any("받는 그대로" in t for t in intent):
        fails.append("'의도 이탈' section never says how the deliverable is opened ('받는 그대로')")
    if not any("검사" in h and has_table(t) for h, t in secs):
        fails.append("no '검사' section with a table")
    sdir = os.path.join(skill_dir, "scripts")
    files = sorted(f for f in os.listdir(sdir) if f.endswith(SCRIPT_EXT)) if os.path.isdir(sdir) else []
    named = set(SCRIPT_REF.findall(body))
    for f in files:
        if f not in named and not f.startswith(HELPER_PREFIX) and f"{f[:-3]}" not in body:
            fails.append(f"scripts/{f} is never mentioned")
    for f in sorted(named - set(files)):
        fails.append(f"names scripts/{f}, which does not exist")
    for f in ("README.md", os.path.join("examples", "compare.json")):
        if not os.path.exists(os.path.join(skill_dir, f)):
            warns.append(f"{f} missing")
    return fails, warns


def find_skills(root):
    for cat in sorted(os.listdir(root)):
        cdir = os.path.join(root, cat)
        if not os.path.isdir(cdir):
            continue
        for s in sorted(os.listdir(cdir)):
            if os.path.exists(os.path.join(cdir, s, "SKILL.md")):
                yield os.path.join(cdir, s)


def main():
    args = sys.argv[1:]
    only = set()
    if "--only" in args:
        i = args.index("--only")
        only, args = set(args[i + 1:]), args[:i]
    root = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")
    total_fail = count = 0
    for d in find_skills(root):
        if only and os.path.basename(d) not in only:
            continue
        count += 1
        fails, warns = lint_skill(d)
        total_fail += len(fails)
        rel = os.path.relpath(d, root)
        print(f"{'FAIL' if fails else 'ok  '} {rel}")
        for m in fails:
            print(f"  [FAIL] {m}")
        for m in warns:
            print(f"  [WARN] {m}")
    print(f"skills: {count}, fail: {total_fail}")
    sys.exit(1 if total_fail else 0)


if __name__ == "__main__":
    main()
