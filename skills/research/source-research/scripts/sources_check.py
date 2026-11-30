#!/usr/bin/env python3
"""Check a research note: every claim traceable to a dated source, sources recent and varied. Standard library only.

Usage: python sources_check.py <note.md> [--window 30] [--today YYYY-MM-DD] [--min-domains 3]
Note format: claims are list items or sentences; a claim cites with a markdown link [text](https://...) or a
reference [1] / [^1]; references are defined in a section whose heading contains 출처/Sources/References as
'- [1] Title, https://..., 2026-11-25' (date = publication or 'as of' date, YYYY-MM-DD).
  FAIL  a claim with a number (%, count, price, date, ranking) and no citation
  FAIL  a reference used but not defined, or a defined source without a URL or without a date
  FAIL  with --window: a cited source older than the window (relative to --today, default today)
  WARN  a vague attribution without citation ("전문가들은", "studies show", "많은 사람들이", "알려져 있다")
  WARN  fewer than --min-domains different sites, or one site behind more than half of the citations
  WARN  a defined source never cited
Prints the numbers it judged by. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import datetime
import os
import re
import sys
from urllib.parse import urlparse

LINK = re.compile(r"\[[^\]]+\]\((https?://[^)\s]+)\)")
REF = re.compile(r"\[\^?(\d+)\](?!\()")
URL = re.compile(r"https?://[^\s)>\],]+")
DATE = re.compile(r"(20\d\d)-(\d\d)-(\d\d)")
NUMBER = re.compile(r"\d\s*(%|퍼센트|명|개|건|회|배|위|만|억|원|달러)|\$\s?\d|\d[\d,.]*\d")
VAGUE = re.compile(r"전문가들은|많은 (사람|사용자)들이|알려져 있다|라고 한다|studies show|experts say|it is known|many people", re.I)
SRC_HEAD = re.compile(r"^#{1,4} .*(출처|sources|references|참고)", re.I)


def split(text):
    """Return (body lines with line numbers, source lines) split at the sources heading."""
    body, src, in_src, fence = [], [], False, False
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if re.match(r"^#{1,4} ", line):
            in_src = bool(SRC_HEAD.match(line))
            continue
        (src if in_src else body).append((i, line))
    return body, src


def claims(body):
    for i, line in body:
        s = line.strip()
        if not s or s.startswith("|---") or s.startswith("<!--") or s.startswith(">"):
            continue
        s = re.sub(r"^([-*]|\d+\.)\s+", "", s)
        for sent in re.split(r"(?<=[.!?])\s+(?=\S)", s) if not s.startswith("|") else [s]:
            if sent.strip():
                yield i, sent.strip()


def main():
    args = sys.argv[1:]
    window, today, min_domains = None, datetime.date.today(), 3
    for flag in ("--window", "--today", "--min-domains"):
        if flag in args:
            i = args.index(flag)
            v = args[i + 1]
            del args[i:i + 2]
            if flag == "--window":
                window = int(v)
            elif flag == "--today":
                today = datetime.date.fromisoformat(v)
            else:
                min_domains = int(v)
    if len(args) != 1 or not os.path.exists(args[0]):
        print(__doc__)
        sys.exit(2)
    text = open(args[0], encoding="utf-8").read()
    body, src = split(text)
    fails, warns = [], []
    defined = {}
    for i, line in src:
        m = re.match(r"^\s*[-*]?\s*\[\^?(\d+)\]:?\s*(.*)", line)
        if not m:
            continue
        n, rest = m.group(1), m.group(2)
        url, date = URL.search(rest), DATE.search(rest)
        defined[n] = (url.group(0) if url else None, datetime.date(*map(int, date.groups())) if date else None, i)
        if not url:
            fails.append(f"line {i}: source [{n}] has no URL")
        if not date:
            fails.append(f"line {i}: source [{n}] has no date (YYYY-MM-DD)")
    cited_refs, cited_urls, n_claims, uncited = set(), [], 0, 0
    for i, sent in claims(body):
        refs, links = REF.findall(sent), LINK.findall(sent)
        cited_refs.update(refs)
        cited_urls += links + [defined[r][0] for r in refs if r in defined and defined[r][0]]
        for r in refs:
            if r not in defined:
                fails.append(f"line {i}: [{r}] is used but not defined in the sources section")
        has_cite = bool(refs or links)
        if NUMBER.search(LINK.sub("", REF.sub("", sent))):
            n_claims += 1
            if not has_cite:
                uncited += 1
                fails.append(f"line {i}: number without a source: {sent[:70]}")
        if VAGUE.search(sent) and not has_cite:
            warns.append(f"line {i}: vague attribution without a source: {sent[:60]}")
    if window is not None:
        for r in sorted(cited_refs, key=int):
            if r in defined and defined[r][1] and (today - defined[r][1]).days > window:
                fails.append(f"source [{r}] is {(today - defined[r][1]).days} days old (window {window})")
    for r, (_, _, i) in defined.items():
        if r not in cited_refs:
            warns.append(f"line {i}: source [{r}] is never cited")
    domains = [urlparse(u).netloc.removeprefix("www.") for u in cited_urls if u]
    counts = {d: domains.count(d) for d in set(domains)}
    if len(counts) < min_domains:
        warns.append(f"{len(counts)} different sites (want {min_domains}+): {', '.join(sorted(counts)) or 'none'}")
    if domains:
        top, k = max(counts.items(), key=lambda x: x[1])
        if k > len(domains) / 2 and len(counts) > 1:
            warns.append(f"{top} is behind {k} of {len(domains)} citations")
    print(f"claims with numbers {n_claims}, uncited {uncited}, sources {len(defined)}, "
          f"citations {len(domains)}, sites {len(counts)}" + (f", window {window} d to {today}" if window else ""))
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
