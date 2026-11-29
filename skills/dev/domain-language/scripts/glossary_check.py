#!/usr/bin/env python3
"""Check that code and docs use the project's glossary words, not their synonyms. Standard library only.

Usage: python glossary_check.py <GLOSSARY.md> <file | folder> [...] [--ext .py,.ts,.md] [--candidates 5]
GLOSSARY.md entries (one per list item):
  - **활성화** (activation): 구매 키로 PC 한 대를 쓸 수 있게 하는 일. 피할 말: 인증, 등록, 라이선스 등록
  The bold word is the term; '(english)' gives code spellings (activation, activate_*, Activation...);
  '피할 말:' / 'avoid:' lists words that mean the same thing and must not be used.
  FAIL  an entry without a definition, or the same term defined twice
  FAIL  an avoided word used in a checked file (file:line, and which term to use instead)
  WARN  a term never used in any checked file (stale glossary)
  WARN  with --candidates N: the N most repeated 2-3 word phrases in docs that are not in the glossary
Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import os
import re
import sys
from collections import Counter

ENTRY = re.compile(r"^\s*[-*]\s+\*\*([^*]+)\*\*\s*(?:\(([^)]*)\))?\s*[:：]?\s*(.*)$")
AVOID = re.compile(r"(?:피할 말|avoid)\s*[:：]\s*(.+)$", re.I)
SKIP_DIRS = {".git", "node_modules", "__pycache__", "dist", "build", ".venv"}


def parse(path):
    terms, fails = {}, []
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        m = ENTRY.match(line)
        if not m:
            continue
        term, code, rest = m.group(1).strip(), (m.group(2) or "").strip(), m.group(3).strip()
        avoid = []
        a = AVOID.search(rest)
        if a:
            avoid = [w.strip(" .\"'") for w in re.split(r"[,，、]", a.group(1)) if w.strip(" .\"'")]
            rest = rest[:a.start()].strip()
        if len(rest) < 5:
            fails.append(f"{path}:{i}: '{term}' has no definition")
        if term in terms:
            fails.append(f"{path}:{i}: '{term}' is defined twice")
        terms[term] = {"code": [c.strip() for c in code.split(",") if c.strip()], "avoid": avoid, "line": i}
    return terms, fails


def files(targets, exts, skip):
    for t in targets:
        if os.path.isfile(t):
            yield t
            continue
        for root, dirs, fs in os.walk(t):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in sorted(fs):
                p = os.path.join(root, f)
                if os.path.splitext(f)[1] in exts and os.path.abspath(p) != skip:
                    yield p


def code_forms(word):
    w = re.sub(r"[^a-z0-9]+", "_", word.lower()).strip("_")
    return {w, w.replace("_", ""), "".join(x.capitalize() for x in w.split("_"))}


def main():
    args = sys.argv[1:]
    exts, cand = {".py", ".ts", ".tsx", ".js", ".md", ".txt", ".html"}, 0
    if "--ext" in args:
        i = args.index("--ext")
        exts = {e if e.startswith(".") else "." + e for e in args[i + 1].split(",")}
        del args[i:i + 2]
    if "--candidates" in args:
        i = args.index("--candidates")
        cand = int(args[i + 1])
        del args[i:i + 2]
    if len(args) < 2 or not os.path.exists(args[0]):
        print(__doc__)
        sys.exit(2)
    terms, fails = parse(args[0])
    warns, used = [], Counter()
    phrases = Counter()
    known = {t.lower() for t in terms} | {c.lower() for v in terms.values() for c in v["code"]}
    checked = 0
    for path in files(args[1:], exts, os.path.abspath(args[0])):
        checked += 1
        for n, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            low = line.lower()
            for term, v in terms.items():
                if term.lower() in low or any(f in line for c in v["code"] for f in code_forms(c)):
                    used[term] += 1
                for bad in v["avoid"]:
                    if re.search(rf"(?<![a-z0-9가-힣]){re.escape(bad.lower())}", low):
                        fails.append(f"{path}:{n}: '{bad}' → use '{term}'")
            if cand and path.endswith(".md"):
                words = re.findall(r"[가-힣A-Za-z]{2,}", line)
                for k in (2, 3):
                    for j in range(len(words) - k + 1):
                        ph = " ".join(words[j:j + k])
                        if ph.lower() not in known:
                            phrases[ph] += 1
    for term in terms:
        if not used[term]:
            warns.append(f"'{term}' is never used in the checked files")
    print(f"terms {len(terms)}, avoided words {sum(len(v['avoid']) for v in terms.values())}, files {checked}")
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    if cand:
        top = [f"{p} ×{c}" for p, c in phrases.most_common(cand) if c > 2]
        if top:
            print("[WARN] repeated phrases not in the glossary: " + "; ".join(top))
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
