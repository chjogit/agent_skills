#!/usr/bin/env python3
"""Run the same test command several times and report tests whose result changes between runs.

Usage: python flaky_runs.py "<test command>" [--runs 5] [--cwd DIR]
  pytest:  add -rA (or -v) so every test's result is printed, e.g. "pytest -q -rA tests"
  jest/vitest: add --verbose (✓ / ✕ lines) or use a reporter that prints one line per test
A test is FLAKY when it passes in one run and fails in another with the same code and input.
The exit code of the command is compared too, so tools whose per-test lines are not recognised
are still caught when the run as a whole flips.
Exit 0 = every run gave the same results, 1 = flaky test or flipping exit code, 2 = usage.
"""
import collections
import re
import subprocess
import sys

PATTERNS = [
    re.compile(r"^(PASSED|FAILED|ERROR|XPASS|XFAIL|SKIPPED)\s+(\S+::\S+)"),           # pytest -rA summary
    re.compile(r"^(\S+::\S+)\s+(PASSED|FAILED|ERROR|XPASS|XFAIL|SKIPPED)\b"),           # pytest -v
    re.compile(r"^\s*(✓|✔|√)\s+(.+?)(?:\s+\(\d+\s*m?s\))?$"),                           # jest/vitest pass
    re.compile(r"^\s*(✕|✗|×)\s+(.+?)(?:\s+\(\d+\s*m?s\))?$"),                           # jest/vitest fail
]
PASS_WORDS = {"PASSED", "XFAIL", "SKIPPED", "✓", "✔", "√"}


def parse(output):
    seen = {}
    for line in output.splitlines():
        for p in PATTERNS:
            m = p.match(line)
            if not m:
                continue
            a, b = m.groups()
            status, name = (a, b) if a.isupper() or a in "✓✔√✕✗×" else (b, a)
            seen[name.strip()] = "pass" if status in PASS_WORDS else "fail"
            break
    return seen


def opt(args, name, default):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


def main():
    args = sys.argv[1:]
    runs, cwd = int(opt(args, "--runs", 5)), opt(args, "--cwd", ".")
    if len(args) != 1 or runs < 2:
        print(__doc__)
        sys.exit(2)
    cmd = args[0]
    results = collections.defaultdict(list)
    codes = []
    for n in range(1, runs + 1):
        r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        codes.append(r.returncode)
        seen = parse(r.stdout + r.stderr)
        for name, res in seen.items():
            results[name].append(res)
        print(f"run {n}: exit {r.returncode}, tests seen {len(seen)}")
    flaky = {k: v for k, v in results.items() if len(set(v)) > 1 or len(v) != runs}
    for name, v in sorted(flaky.items()):
        print(f"[FLAKY] {name}: {v.count('pass')} pass / {v.count('fail')} fail / {runs - len(v)} missing in {runs} runs")
    if len(set(codes)) > 1:
        print(f"[FLAKY] exit code changed between runs: {codes}")
    if not results:
        print("[WARN] no per-test lines recognised; only the exit code was compared (add -rA / --verbose)")
    print(f"tests: {len(results)}, flaky: {len(flaky)}, runs: {runs}")
    sys.exit(1 if flaky or len(set(codes)) > 1 else 0)


if __name__ == "__main__":
    main()
