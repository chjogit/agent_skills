#!/usr/bin/env python3
"""Check a security review's findings file before anyone acts on it. Standard library only.

Usage: python findings_check.py <findings.json> [--root DIR]
For a review of code you own or are authorized to test. findings.json:
  {"scope": "what was reviewed", "authorization": "own repo | written permission: <who, when>",
   "findings": [{"id": "F1", "title": "...", "file": "app/views.py", "line": 42,
                 "evidence": "exact text found at that line", "likelihood": "low|medium|high",
                 "impact": "low|medium|high", "severity": "info|low|medium|high|critical",
                 "status": "confirmed|needs_validation|hardening|fixed", "found_by": "...", "validated_by": "...",
                 "unresolved": "the fact still missing (needs_validation)", "fix": "...",
                 "fixed_in": "commit / PR (fixed)", "retest": "how it was re-checked (fixed)",
                 "fixed_evidence": "the new text at that line (fixed, optional)"}]}
  FAIL  no scope or no authorization statement
  FAIL  a finding whose file does not exist under --root, whose line is out of range, or whose evidence
        is not within 3 lines of that line (the finding points at code that is not there)
  FAIL  severity that does not follow likelihood x impact (table below), or a 'hardening' note above 'low'
  FAIL  'confirmed' without validated_by, or validated by the same reviewer who found it
  FAIL  'fixed' without fix, fixed_in and retest, or whose evidence is still near the line (the vulnerable code
        is still there), or whose fixed_evidence is not near the line. A fixed finding keeps its original
        severity, so the report still shows what was found.
  WARN  'needs_validation' without 'unresolved', 'confirmed' without 'fix', duplicate file:line,
        'fixed' whose file no longer exists (removed: say so in 'fix')
severity table: high x high = critical; high x medium = high; medium x medium, high x low = medium; rest = low.
Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import json
import os
import sys

LEVEL = {"low": 1, "medium": 2, "high": 3}
ORDER = ["info", "low", "medium", "high", "critical"]


def expected(likelihood, impact):
    a, b = sorted((LEVEL[likelihood], LEVEL[impact]), reverse=True)
    return {(3, 3): "critical", (3, 2): "high", (2, 2): "medium", (3, 1): "medium"}.get((a, b), "low")


def main():
    args = sys.argv[1:]
    root = None
    if "--root" in args:
        i = args.index("--root")
        root = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1 or not os.path.exists(args[0]):
        print(__doc__)
        sys.exit(2)
    root = root or os.path.dirname(os.path.abspath(args[0]))
    data = json.load(open(args[0], encoding="utf-8"))
    fails, warns = [], []
    for key in ("scope", "authorization"):
        if not str(data.get(key, "")).strip():
            fails.append(f"no '{key}': say what was reviewed and why you may review it")
    seen = {}
    counts = {}
    for f in data.get("findings", []):
        fid = f.get("id", "?")
        status = f.get("status", "")
        counts[status] = counts.get(status, 0) + 1
        path = os.path.join(root, f.get("file", ""))
        if status == "fixed":
            for k in ("fix", "fixed_in", "retest"):
                if not str(f.get(k, "")).strip():
                    fails.append(f"{fid}: fixed without '{k}'")
        if status == "fixed" and f.get("file") and not os.path.isfile(path):
            warns.append(f"{fid}: fixed, and {f['file']} no longer exists")
        elif status == "fixed" and f.get("file"):
            lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
            ln = int(f.get("line") or 0)
            near = "\n".join(lines[max(0, ln - 4):ln + 3])
            ev = str(f.get("evidence", "")).strip()
            if ev and ev in near:
                fails.append(f"{fid}: marked fixed but the evidence is still at {f['file']}:{ln}")
            new = str(f.get("fixed_evidence", "")).strip()
            if new and new not in near:
                fails.append(f"{fid}: fixed_evidence not found near {f['file']}:{ln}")
        elif not f.get("file") or not os.path.isfile(path):
            fails.append(f"{fid}: file '{f.get('file')}' does not exist under {root}")
        else:
            lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
            ln = int(f.get("line") or 0)
            if not 1 <= ln <= len(lines):
                fails.append(f"{fid}: line {ln} is outside {f['file']} ({len(lines)} lines)")
            else:
                ev = str(f.get("evidence", "")).strip()
                near = "\n".join(lines[max(0, ln - 4):ln + 3])
                if not ev or ev not in near:
                    fails.append(f"{fid}: evidence not found near {f['file']}:{ln}")
            where = f"{f['file']}:{f.get('line')}"
            if where in seen:
                warns.append(f"{fid}: same place as {seen[where]} ({where})")
            seen[where] = fid
        lk, im, sev = f.get("likelihood"), f.get("impact"), f.get("severity")
        if lk not in LEVEL or im not in LEVEL or sev not in ORDER:
            fails.append(f"{fid}: likelihood/impact must be low|medium|high and severity one of {ORDER}")
        elif status == "hardening":
            if ORDER.index(sev) > ORDER.index("low"):
                fails.append(f"{fid}: a hardening note (another layer already stops it) cannot be '{sev}'")
        elif sev != expected(lk, im):
            fails.append(f"{fid}: severity '{sev}' but likelihood {lk} x impact {im} = '{expected(lk, im)}'")
        if status == "confirmed":
            if not f.get("validated_by"):
                fails.append(f"{fid}: confirmed without validated_by")
            elif f.get("validated_by") == f.get("found_by"):
                fails.append(f"{fid}: validated by the same reviewer who found it ({f.get('found_by')})")
            if not f.get("fix"):
                warns.append(f"{fid}: confirmed without a fix")
        elif status == "needs_validation":
            if not f.get("unresolved"):
                warns.append(f"{fid}: needs_validation without 'unresolved' (which fact is missing?)")
        elif status not in ("hardening", "fixed"):
            fails.append(f"{fid}: status '{status}' is not confirmed|needs_validation|hardening|fixed")
    print(f"findings {len(data.get('findings', []))}  " + "  ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
