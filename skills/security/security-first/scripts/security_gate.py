#!/usr/bin/env python3
"""Run the security checks that tools can decide, for every project found under a folder.

Usage: python security_gate.py <repo_dir> [--strict] [--skip secrets,django,pip,npm] [--npm-level high]
  secrets  scan_secrets.py over the whole folder
  django   `python manage.py check --deploy --fail-level WARNING` next to each manage.py
           (set DJANGO_SETTINGS_MODULE / env vars the way production does, or the check sees dev settings)
  pip      `pip-audit -r requirements*.txt`, or `pip-audit .` for a pyproject.toml project
  npm      `npm audit --omit=dev --audit-level=<level>` next to each package-lock.json
A check whose tool is not installed is SKIP (a WARN). --strict turns SKIP into FAIL, for CI.
Input validation, authorization and error messages still need a human review; this does not judge them.
Exit 0 = no FAIL, 1 = a FAIL, 2 = usage.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IGNORE = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", "_to_delete"}
TIMEOUT = 600


def opt(args, name, default):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


def find(root, names):
    hits = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in IGNORE]
        hits += [os.path.join(dp, f) for f in fns if f in names or (f.startswith("requirements") and f.endswith(".txt") and "requirements" in names)]
    return sorted(hits)


def run(label, cmd, cwd):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return "FAIL", f"{label}: timed out after {TIMEOUT}s"
    tail = "\n".join(("    " + l) for l in (r.stdout + r.stderr).strip().splitlines()[-12:])
    return ("ok" if r.returncode == 0 else "FAIL"), f"{label}: exit {r.returncode}\n{tail}"


def checks(root, skip, npm_level):
    out = []
    if "secrets" not in skip:
        out.append(run("secrets", [sys.executable, os.path.join(HERE, "scan_secrets.py"), root], root))
    if "django" not in skip:
        for m in find(root, {"manage.py"}):
            out.append(run(f"django check --deploy ({os.path.relpath(m, root)})",
                           [sys.executable, "manage.py", "check", "--deploy", "--fail-level", "WARNING"],
                           os.path.dirname(m)))
    if "pip" not in skip:
        reqs = find(root, {"requirements"})
        pyprojects = [p for p in find(root, {"pyproject.toml"})
                      if not any(os.path.dirname(r) == os.path.dirname(p) for r in reqs)]
        targets = [(r, ["-r", os.path.basename(r)]) for r in reqs] + [(p, ["."]) for p in pyprojects]
        tool = shutil.which("pip-audit")
        for path, extra in targets:
            label = f"pip-audit ({os.path.relpath(path, root)})"
            out.append(("SKIP", f"{label}: pip-audit not installed (pip install pip-audit)") if not tool
                       else run(label, [tool, *extra], os.path.dirname(path)))
    if "npm" not in skip:
        tool = shutil.which("npm")
        for lock in find(root, {"package-lock.json"}):
            label = f"npm audit ({os.path.relpath(lock, root)})"
            out.append(("SKIP", f"{label}: npm not installed") if not tool
                       else run(label, [tool, "audit", "--omit=dev", f"--audit-level={npm_level}"], os.path.dirname(lock)))
    return out


def main():
    args = sys.argv[1:]
    strict = "--strict" in args
    if strict:
        args.remove("--strict")
    skip = set(filter(None, opt(args, "--skip", "").split(",")))
    npm_level = opt(args, "--npm-level", "high")
    if len(args) != 1 or not os.path.isdir(args[0]):
        print(__doc__)
        sys.exit(2)
    results = checks(os.path.abspath(args[0]), skip, npm_level)
    fails = 0
    for status, msg in results:
        bad = status == "FAIL" or (strict and status == "SKIP")
        fails += bad
        print(f"[{'FAIL' if bad else status.upper() if status != 'ok' else 'ok'}] {msg}")
    found = {m.split(":")[0].split(" (")[0] for _, m in results}
    print(f"checks run: {len(results)} ({', '.join(sorted(found)) or 'none'}), fail: {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
