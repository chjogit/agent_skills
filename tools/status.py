#!/usr/bin/env python3
"""Run every skill's 'after' commands now and write one on/off badge per skill.

Usage: python tools/status.py [--out _badges] [--only name ...]
For each skills/<category>/<skill>/examples/compare.json:
  - copies the skill folder to a temp dir (so the commands leave nothing behind), runs before.run there
    (some 'before' commands make the inputs both sides share; their exit code is not judged), then after.run
  - on   = every command exited 0 and the skill passes tools/skill_lint.py
  - off  = a command failed (or after.may_fail is not set and the exit was not 0), or the lint failed
  - n/a  = a command needs something this machine lacks (a Python module, a program, a browser)
Writes <out>/<skill>.json (shields.io endpoint format), <out>/all.json (summary + time) and <out>/status.md.
The README shows them via https://img.shields.io/endpoint?url=<raw badges branch>/<skill>.json, and the
GitHub workflow .github/workflows/skills.yml refreshes them on every push to main and once a day.
Exit 0 = nothing off, 1 = at least one off.
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import skill_lint  # noqa: E402

MISSING = re.compile(r"ModuleNotFoundError|No module named|command not found|Executable doesn't exist|"
                     r"not installed|playwright install|No such file or directory: '(ffmpeg|ffprobe|blender|mmdc)'")
COLORS = {"on": "brightgreen", "off": "red", "n/a": "lightgrey"}


def run_skill(skill_dir):
    spec = json.load(open(os.path.join(skill_dir, "examples", "compare.json"), encoding="utf-8"))
    after = spec.get("after", {})
    fails, _ = skill_lint.lint_skill(skill_dir)
    if fails:
        return "off", [f"lint: {f}" for f in fails]
    notes = []
    with tempfile.TemporaryDirectory(prefix="skill-status-") as tmp:
        work = os.path.join(tmp, os.path.basename(skill_dir))
        shutil.copytree(skill_dir, work, ignore=shutil.ignore_patterns("__pycache__"))
        for cmd in spec.get("before", {}).get("run", []):
            try:
                subprocess.run(cmd, shell=True, cwd=work, capture_output=True, text=True, timeout=600)
            except subprocess.TimeoutExpired:
                return "off", [f"timeout (before): {cmd}"]
        for cmd in after.get("run", []):
            try:
                r = subprocess.run(cmd, shell=True, cwd=work, capture_output=True, text=True, timeout=600)
            except subprocess.TimeoutExpired:
                return "off", notes + [f"timeout: {cmd}"]
            out = r.stdout + r.stderr
            if r.returncode == 0 or after.get("may_fail"):
                notes.append(f"exit {r.returncode}: {cmd}")
                continue
            if MISSING.search(out):
                line = next((ln for ln in out.splitlines() if MISSING.search(ln)), "").strip()
                return "n/a", notes + [f"needs: {line[:160]}"]
            tail = " | ".join(out.strip().splitlines()[-3:])[:300]
            return "off", notes + [f"exit {r.returncode}: {cmd}", tail]
    return "on", notes


def main():
    args = sys.argv[1:]
    out = "_badges"
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    only = set(args[args.index("--only") + 1:]) if "--only" in args else set()
    os.makedirs(out, exist_ok=True)
    results = {}
    for skill_dir in skill_lint.find_skills(os.path.join(ROOT, "skills")):
        name = os.path.basename(skill_dir)
        if only and name not in only:
            continue
        if not os.path.exists(os.path.join(skill_dir, "examples", "compare.json")):
            state, notes = "n/a", ["no examples/compare.json"]
        else:
            state, notes = run_skill(skill_dir)
        results[name] = {"state": state, "notes": notes}
        json.dump({"schemaVersion": 1, "label": "status", "message": state, "color": COLORS[state]},
                  open(os.path.join(out, f"{name}.json"), "w"), ensure_ascii=False)
        print(f"[{state:3}] {name}" + (f"  {notes[-1]}" if state != "on" and notes else ""))
    counts = {s: sum(r["state"] == s for r in results.values()) for s in COLORS}
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    json.dump({"schemaVersion": 1, "label": "skills on",
               "message": f"{counts['on']}/{len(results)}",
               "color": "brightgreen" if counts["off"] == 0 else "red"},
              open(os.path.join(out, "all.json"), "w"))
    json.dump({"checked": when, "counts": counts, "skills": results},
              open(os.path.join(out, "status.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(out, "status.md"), "w", encoding="utf-8") as f:
        f.write(f"# Skill status ({when})\n\n| skill | state | detail |\n|---|---|---|\n")
        for name, r in results.items():
            detail = (r["notes"][-1] if r["notes"] else "").replace("|", "\\|")
            f.write(f"| {name} | {r['state']} | {detail} |\n")
    print(f"on {counts['on']}, off {counts['off']}, n/a {counts['n/a']}  ({when}) -> {out}/")
    sys.exit(1 if counts["off"] else 0)


if __name__ == "__main__":
    main()
