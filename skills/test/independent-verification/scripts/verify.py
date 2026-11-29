#!/usr/bin/env python3
"""Evidence-first verification: run deterministic checks and compare A/B metrics.

Usage:
  python verify.py run [--cmd "<command>" ...] [--out verification.md] [--cwd DIR]
      Without --cmd, detects checks: ./check.sh, npm typecheck/lint/test/build, pytest, ruff, mypy.
      Writes a report with each command, exit code and output tail, plus empty
      "검증하지 못한 것 / 열린 위험" sections that must be filled before reporting done.
  python verify.py ab <before.json> <after.json> [--lower metric ...] [--tol 0.0]
      Same-input baseline comparison. JSON = {"metric": number, ...}.
      Metrics listed with --lower are better when smaller; others better when larger.
      Exit 1 if any metric regressed beyond --tol (relative, e.g. 0.02 = 2%).
Exit 0 = all pass, 1 = a check failed or a regression was found.
"""
import json, os, shutil, subprocess, sys, time


def opt_all(args, name):
    vals = []
    while name in args:
        i = args.index(name); vals.append(args[i + 1]); del args[i:i + 2]
    return vals


def opt(args, name, default):
    v = opt_all(args, name)
    return v[-1] if v else default


def detect(cwd):
    cmds = []
    if os.path.exists(os.path.join(cwd, "check.sh")):
        cmds.append("bash check.sh")
    pkg = os.path.join(cwd, "package.json")
    if os.path.exists(pkg):
        scripts = json.load(open(pkg, encoding="utf-8")).get("scripts", {})
        cmds += [f"npm run {s} --silent" for s in ("typecheck", "lint", "test", "build") if s in scripts]
    py = any(os.path.exists(os.path.join(cwd, f)) for f in ("pyproject.toml", "pytest.ini", "setup.cfg", "tests"))
    if py and shutil.which("pytest"): cmds.append("pytest -q")
    if py and shutil.which("ruff"): cmds.append("ruff check .")
    if py and shutil.which("mypy") and os.path.exists(os.path.join(cwd, "pyproject.toml")): cmds.append("mypy .")
    return cmds


def run(args):
    cwd = opt(args, "--cwd", ".")
    out = opt(args, "--out", "verification.md")
    cmds = opt_all(args, "--cmd") or detect(cwd)
    if not cmds:
        print("no checks found: pass --cmd, or add check.sh / test scripts"); sys.exit(1)
    rows, failed = [], 0
    for c in cmds:
        t = time.time()
        r = subprocess.run(c, shell=True, cwd=cwd, capture_output=True, text=True)
        dt = time.time() - t
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
        failed += r.returncode != 0
        rows.append((c, r.returncode, dt, tail))
        print(f"{'PASS' if r.returncode == 0 else 'FAIL'}  ({dt:.1f}s)  {c}")
    with open(os.path.join(cwd, out), "w", encoding="utf-8") as f:
        f.write(f"# Verification ({time.strftime('%Y-%m-%d %H:%M')})\n\n## 실행한 것\n")
        for c, code, dt, tail in rows:
            f.write(f"\n### `{c}` → exit {code} ({dt:.1f}s)\n```\n{tail}\n```\n")
        f.write("\n## 반박 검토 (거절할 이유)\n- \n\n## 회귀 확인\n- \n\n## 검증하지 못한 것\n- \n\n## 열린 위험\n- \n")
    print(f"report: {os.path.join(cwd, out)}  (fill the empty sections before reporting done)")
    sys.exit(1 if failed else 0)


def ab(args):
    lower = set(opt_all(args, "--lower"))
    tol = float(opt(args, "--tol", "0"))
    a, b = (json.load(open(p, encoding="utf-8")) for p in args[:2])
    regress = 0
    print(f"{'metric':28} {'before':>12} {'after':>12} {'change':>9}  verdict")
    for k in sorted(set(a) | set(b)):
        if k not in a or k not in b:
            print(f"{k:28} {'missing in ' + ('before' if k not in a else 'after'):>34}"); regress += 1; continue
        x, y = float(a[k]), float(b[k])
        rel = (y - x) / abs(x) if x else (0.0 if y == x else float("inf"))
        worse = (rel > tol) if k in lower else (rel < -tol)
        better = (rel < 0) if k in lower else (rel > 0)
        regress += worse
        verdict = "REGRESSED" if worse else "better" if better else "same" if rel == 0 else "worse (within tol)"
        print(f"{k:28} {x:12.4g} {y:12.4g} {rel * 100:8.1f}%  {verdict}")
    print("result:", "FAIL (regression)" if regress else "PASS")
    sys.exit(1 if regress else 0)


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("run", "ab"):
        print(__doc__); sys.exit(2)
    (run if args[0] == "run" else ab)(args[1:])


if __name__ == "__main__":
    main()
