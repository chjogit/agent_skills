#!/usr/bin/env python3
"""Check that a ticket list covers a spec and can be worked in order. Standard library only.

Usage: python tickets_check.py <spec.md> <tickets.md>
tickets.md: one '## T<n> <title>' per ticket, with list items
  - 막힘: T1, T2      (or 'blocked by:'; '없음' / 'none' when it can start now)
  - 조건: 1, 3        (or 'covers:'; numbers of the spec's 완료 조건 items, counted from 1)
  - 확인: `pytest tests/test_x.py::test_y`   (or 'check:'; how to see it is done)
  FAIL  a ticket without 확인 (a command in backticks, a test path, or a number)
  FAIL  막힘 names a ticket that does not exist, or the tickets block each other in a cycle
  FAIL  a spec 완료 조건 item that no ticket covers, or 조건 names an item the spec does not have
  WARN  a ticket that covers more than 2 conditions (split it), or a ticket that covers none
Prints the order to work in, with what can start now. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import os
import re
import sys

KEY = {"막힘": "block", "blocked by": "block", "조건": "cover", "covers": "cover", "확인": "check", "check": "check"}


def spec_conditions(text):
    m = re.search(r"^##[^\n]*완료 조건[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return [ln.strip() for ln in (m.group(1) if m else "").splitlines() if re.match(r"\s*[-*] \[[ xX]\]", ln)]


def tickets(text):
    out = {}
    for block in re.split(r"^(?=## )", text, flags=re.M):
        h = re.match(r"## (T\d+)\s*(.*)", block)
        if not h:
            continue
        t = {"title": h.group(2).strip(), "block": [], "cover": [], "check": ""}
        for k, v in re.findall(r"^\s*[-*]\s*([^:：\n]+)[:：]\s*(.*)$", block, re.M):
            key = KEY.get(k.strip().lower())
            if key == "block":
                t["block"] = re.findall(r"T\d+", v)
            elif key == "cover":
                t["cover"] = [int(x) for x in re.findall(r"\d+", v)]
            elif key == "check":
                t["check"] = v.strip()
        out[h.group(1)] = t
    return out


def main():
    if len(sys.argv) != 3 or not all(os.path.exists(p) for p in sys.argv[1:]):
        print(__doc__)
        sys.exit(2)
    conds = spec_conditions(open(sys.argv[1], encoding="utf-8").read())
    ts = tickets(open(sys.argv[2], encoding="utf-8").read())
    fails, warns = [], []
    for tid, t in ts.items():
        if not re.search(r"`[^`]+`|tests?/|\d", t["check"]):
            fails.append(f"{tid}: no 확인 (a command, test path or number)")
        for b in t["block"]:
            if b not in ts:
                fails.append(f"{tid}: 막힘 {b} is not a ticket")
        for c in t["cover"]:
            if not 1 <= c <= len(conds):
                fails.append(f"{tid}: 조건 {c} is not in the spec (it has {len(conds)})")
        if len(t["cover"]) > 2:
            warns.append(f"{tid}: covers {len(t['cover'])} conditions; split it")
        if not t["cover"]:
            warns.append(f"{tid}: covers no 완료 조건 (is it needed?)")
    covered = {c for t in ts.values() for c in t["cover"]}
    for i, c in enumerate(conds, 1):
        if i not in covered:
            fails.append(f"spec 완료 조건 {i} has no ticket: {c[6:60]}")
    order, done, level = [], set(), 0
    while len(done) < len(ts):
        ready = [t for t in ts if t not in done and all(b in done or b not in ts for b in ts[t]["block"])]
        if not ready:
            fails.append("cycle: " + ", ".join(sorted(t for t in ts if t not in done)) + " block each other")
            break
        order.append(ready)
        done |= set(ready)
        level += 1
    print(f"tickets {len(ts)}, spec conditions {len(conds)}, covered {len(covered & set(range(1, len(conds) + 1)))}")
    for i, step in enumerate(order, 1):
        print(f"  step {i}{' (start now)' if i == 1 else ''}: " + ", ".join(f"{t} {ts[t]['title']}" for t in step))
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
