#!/usr/bin/env python3
"""Evidence-first verification: run deterministic checks and compare A/B metrics.

Usage:
  python verify.py run [--cmd "<command>" ...] [--intent "<the request, verbatim>"] [--out verification.md] [--cwd DIR]
      Without --cmd, detects checks: ./check.sh, npm typecheck/lint/test/build, pytest, ruff, mypy.
      Writes a report: 의도 (request, who sees what, intended effects), each command with exit code and output tail,
      then sections to fill before reporting done: 반박 검토, 의도 이탈, 재발 방지, 회귀 확인, 검증하지 못한 것, 열린 위험.
  python verify.py check [verification.md]
      FAIL while a required section is empty, while 의도 이탈 does not name the deliverables you looked at
      ("- 확인한 결과물: ..."), or while a listed deviation has no resolution ("<what> → 없앰 | 명세에 추가: <reason>").
  python verify.py ab <before.json> <after.json> [--lower metric ...] [--tol 0.0]
      Same-input baseline comparison. JSON = {"metric": number, ...}.
      Metrics listed with --lower are better when smaller; others better when larger.
      Exit 1 if any metric regressed beyond --tol (relative, e.g. 0.02 = 2%).
Exit 0 = all pass, 1 = a check failed or a regression was found.
"""
import json, os, re, shutil, subprocess, sys, time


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
    intent = opt(args, "--intent", "")
    with open(os.path.join(cwd, out), "w", encoding="utf-8") as f:
        f.write(f"# Verification ({time.strftime('%Y-%m-%d %H:%M')})\n\n")
        f.write("## 의도\n"
                f"- 요청 원문: {intent}\n"
                "- 보는 사람과 보는 방식: \n"
                "- 의도한 연출 (잠깐 이상해 보여도 되는 것과 그 시간): \n\n")
        f.write("## 실행한 것\n")
        for c, code, dt, tail in rows:
            f.write(f"\n### `{c}` → exit {code} ({dt:.1f}s)\n```\n{tail}\n```\n")
        f.write("\n## 반박 검토 (거절할 이유)\n- \n\n"
                "## 의도 이탈 (사람이 실제로 받는 결과물 중 요청·명세에 없는 것)\n"
                "- 확인한 결과물: \n"
                "<!-- 항목마다: - <보인 것> → 없앰 | 명세에 추가: <이유>. 없으면 '- 이탈 없음' -->\n\n"
                "## 재발 방지 (이탈을 잡는 검사를 추가했나)\n- \n\n"
                "## 회귀 확인\n- \n\n## 검증하지 못한 것\n- \n\n## 열린 위험\n- \n")
    print(f"report: {os.path.join(cwd, out)}  (fill it, then: python verify.py check {out})")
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


REQUIRED = ["의도", "반박 검토", "의도 이탈", "검증하지 못한 것", "열린 위험"]


def check(args):
    path = args[0] if args else "verification.md"
    text = open(path, encoding="utf-8").read()
    sections = {}
    for m in re.finditer(r"(?m)^## (.+)$", text):
        end = text.find("\n## ", m.end())
        sections[m.group(1)] = re.sub(r"<!--.*?-->", "", text[m.end():end if end > 0 else len(text)], flags=re.S)
    fails = []
    for name in REQUIRED:
        body = next((v for k, v in sections.items() if k.startswith(name)), None)
        if body is None:
            fails.append(f"section '{name}' missing"); continue
        filled = [l for l in body.splitlines() if l.strip().startswith("-") and re.sub(r"^-\s*([^:]*:)?\s*", "", l.strip())]
        if not filled:
            fails.append(f"section '{name}' is empty")
    intent = next((v for k, v in sections.items() if k.startswith("의도") and not k.startswith("의도 이탈")), "")
    if intent and not re.search(r"요청 원문:\s*\S", intent):
        fails.append("의도: the request is not written down (요청 원문)")
    dev = next((v for k, v in sections.items() if k.startswith("의도 이탈")), "")
    if dev:
        if not re.search(r"확인한 결과물:\s*\S", dev):
            fails.append("의도 이탈: name the deliverables you looked at as the person will see them (- 확인한 결과물: ...)")
        for l in dev.splitlines():
            l = l.strip()
            if l.startswith("-") and "확인한 결과물" not in l and "이탈 없음" not in l and "→" not in l and len(l) > 2:
                fails.append(f"의도 이탈: '{l[1:].strip()[:50]}' has no resolution (→ 없앰 | 명세에 추가: 이유)")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail)  {path}")
    sys.exit(1 if fails else 0)


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("run", "ab", "check"):
        print(__doc__); sys.exit(2)
    {"run": run, "ab": ab, "check": check}[args[0]](args[1:])


if __name__ == "__main__":
    main()
