#!/usr/bin/env python3
"""Guard rails for the i2nutypo kinetic typography engine.

Usage: python check_engine.py [repo_dir] [--src src] [--verify]
  1. determinism: Math.random / Date.now / performance.now / new Date() in render code
  2. forbidden features: LLM API calls, upload endpoints, vocaloid styles, sound effects
  3. MOTIONS array: entries may only be appended (compares with git HEAD when available)
  --verify  also runs the npm scripts that exist: typecheck, lint, test, build
Test files (*.test.*, *.spec.*, __tests__) are skipped. Exit 0 = pass, 1 = fail.
"""
import json, os, re, subprocess, sys

EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs")
RULES = [
    ("nondeterministic", re.compile(r"\bMath\.random\s*\(|\bDate\.now\s*\(|\bperformance\.now\s*\(|\bnew Date\s*\(\s*\)")),
    ("LLM/API call", re.compile(r"(?i)api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis|@anthropic-ai/sdk|from ['\"]openai['\"]")),
    ("server upload", re.compile(r"(?i)fetch\([^)]*(upload|/api/)|FormData\(\).*append|axios\.post")),
    ("vocaloid style", re.compile(r"(?i)vocaloid|보컬로이드|miku")),
    ("sound effect", re.compile(r"(?i)\bsfx\b|soundEffect|효과음")),
]
SKIP = re.compile(r"(\.test\.|\.spec\.|__tests__|/node_modules/|/dist/)")
MOTIONS = re.compile(r"MOTIONS\s*(?::[^=]+)?=\s*\[(.*?)\]", re.S)


def items(src):
    m = MOTIONS.search(src)
    if not m:
        return None
    body = re.sub(r"//[^\n]*", "", m.group(1))
    out = []
    for quoted, id_val in re.findall(r"\bid\s*:\s*['\"]([^'\"]+)|['\"]([^'\"]+)['\"]", body):
        out.append((quoted or id_val).strip())
    return out


def git_show(root, rel):
    r = subprocess.run(["git", "-C", root, "show", f"HEAD:{rel}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main():
    args = sys.argv[1:]
    verify = "--verify" in args
    if verify: args.remove("--verify")
    src = "src"
    if "--src" in args:
        i = args.index("--src"); src = args[i + 1]; del args[i:i + 2]
    root = args[0] if args else "."
    base = os.path.join(root, src)
    fails = []
    for dp, dns, fns in os.walk(base):
        dns[:] = [d for d in dns if d not in ("node_modules", "dist", "__tests__")]
        for fn in fns:
            p = os.path.join(dp, fn)
            if not fn.endswith(EXT) or SKIP.search(p.replace(os.sep, "/")):
                continue
            text = open(p, encoding="utf-8", errors="ignore").read()
            for n, line in enumerate(text.splitlines(), 1):
                if line.strip().startswith(("//", "*")):
                    continue
                for name, rx in RULES:
                    if rx.search(line):
                        fails.append(f"{name}: {os.path.relpath(p, root)}:{n}  {line.strip()[:70]}")
            now = items(text)
            if now is not None:
                old_src = git_show(root, os.path.relpath(p, root).replace(os.sep, "/"))
                old = items(old_src) if old_src else None
                if old and now[:len(old)] != old:
                    fails.append(f"MOTIONS changed in the middle (append only): {os.path.relpath(p, root)}")
                print(f"MOTIONS: {len(now)} entries" + (f" (HEAD {len(old)})" if old else ""))
    if verify:
        pkg = os.path.join(root, "package.json")
        scripts = json.load(open(pkg)).get("scripts", {}) if os.path.exists(pkg) else {}
        npm = "npm.cmd" if os.name == "nt" else "npm"
        for s in ("typecheck", "lint", "test", "build"):
            if s not in scripts:
                print(f"skip npm run {s} (not defined)"); continue
            r = subprocess.run([npm, "run", s, "--silent"], cwd=root)
            print(f"npm run {s}: {'ok' if r.returncode == 0 else 'FAIL'}")
            if r.returncode: fails.append(f"npm run {s} failed")
    for f in fails:
        print(f"[FAIL] {f}")
    print("result:", "FAIL" if fails else "PASS", "(headless frame check is still manual)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
