#!/usr/bin/env python3
"""List-first, approve, reversible cleanup of working files.

Usage:
  python cleanup.py scan <dir> [--older-days 14] [--out cleanup-plan.json]
      Lists candidates with size and why, split into SAFE (regenerable) and REVIEW
      (may still be needed). Protected items (sources, releases, handoff docs, final
      outputs) are never listed. Nothing is deleted.
  python cleanup.py apply <cleanup-plan.json> [--include-review] [--log progress.md]
      Moves SAFE items (and REVIEW only with --include-review, after explicit approval)
      into <dir>/_to_delete/<timestamp>/ keeping relative paths, so it can be undone.
      Appends what moved and the size freed to the log file.
  python cleanup.py undo <dir>/_to_delete/<timestamp>
      Moves everything back.
  python cleanup.py backup <file>
      Copies <file> to <file>.bak before replacing an installed build, prints restore command.
Permanently emptying _to_delete/ is left to the user.
"""
import datetime, fnmatch, json, os, shutil, sys, time

SAFE_DIRS = ["__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".coverage_html", "htmlcov",
             ".parcel-cache", ".turbo", ".cache", "coverage", "test-results", "playwright-report"]
SAFE_FILES = ["*.pyc", "*.tmp", "*.temp", "*.swp", "*~", ".DS_Store", "Thumbs.db", ".coverage", "npm-debug.log*",
              "*.orig", "*.rej"]
REVIEW_DIRS = ["build", "dist", "out", ".next", "tmp", "temp", "output", "outputs", "renders", "node_modules"]
REVIEW_FILES = ["*.log", "*.bak", "*.mp4", "*.wav", "*.zip"]
PROTECT = ["raw", "src", "release", "releases", ".git", "_to_delete", "docs", "specs"]
PROTECT_FILES = ["progress.md", "STATE.md", "CLAUDE.md", "README*", "HANDOFF*", "*final*", "*최종*", "*release*",
                 "*.vst3", "*.exe", "*.msi", "*.dmg", "*.env", ".env*", "package.json", "*.lock"]


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs
               if os.path.isfile(os.path.join(d, f)))


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024: return f"{n:.0f}{u}" if u == "B" else f"{n:.1f}{u}"
        n /= 1024
    return f"{n:.1f}TB"


def match(name, pats):
    return any(fnmatch.fnmatch(name.lower(), p.lower()) for p in pats)


def protected_inside(p):
    """Protected files or folders under p (a folder that would otherwise be moved whole)."""
    hits = []
    for d, dns, fns in os.walk(p):
        hits += [os.path.join(d, x) for x in dns if x in PROTECT]
        hits += [os.path.join(d, f) for f in fns if match(f, PROTECT_FILES)]
    return hits


def scan(args):
    root = os.path.abspath(args[0]); older = float(opt(args, "--older-days", 14))
    out = opt(args, "--out", os.path.join(root, "cleanup-plan.json"))
    cut = time.time() - older * 86400
    items, guarded = [], []
    for d, dns, fns in os.walk(root):
        keep = []
        for dn in dns:
            p = os.path.join(d, dn)
            if dn in PROTECT:
                continue
            if dn in SAFE_DIRS + REVIEW_DIRS:
                inside = protected_inside(p)
                if inside:
                    guarded.append((os.path.relpath(p, root), [os.path.relpath(x, root) for x in inside]))
                    keep.append(dn)
                    continue
            if dn in SAFE_DIRS:
                items.append({"path": os.path.relpath(p, root), "kind": "SAFE", "why": "regenerable cache"})
            elif dn in REVIEW_DIRS:
                why = "build/output folder" + (" (old)" if os.path.getmtime(p) < cut else " (recent)")
                items.append({"path": os.path.relpath(p, root), "kind": "REVIEW", "why": why})
            else:
                keep.append(dn)
        dns[:] = keep
        for fn in fns:
            p = os.path.join(d, fn)
            if match(fn, PROTECT_FILES):
                continue
            if match(fn, SAFE_FILES):
                items.append({"path": os.path.relpath(p, root), "kind": "SAFE", "why": "temp/editor file"})
            elif match(fn, REVIEW_FILES) and os.path.getmtime(p) < cut:
                items.append({"path": os.path.relpath(p, root), "kind": "REVIEW", "why": f"older than {older:.0f} days"})
    for it in items:
        it["bytes"] = size(os.path.join(root, it["path"]))
    items.sort(key=lambda x: (x["kind"], -x["bytes"]))
    json.dump({"root": root, "created": datetime.datetime.now().isoformat(timespec="seconds"), "items": items},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for kind in ("SAFE", "REVIEW"):
        group = [i for i in items if i["kind"] == kind]
        print(f"\n{kind} ({len(group)} items, {human(sum(i['bytes'] for i in group))})"
              + ("  -- needs explicit approval" if kind == "REVIEW" else ""))
        for i in group[:40]:
            print(f"  {human(i['bytes']):>8}  {i['path']}  [{i['why']}]")
        if len(group) > 40: print(f"  ... {len(group) - 40} more in plan file")
    if guarded:
        print("\nPROTECTED inside candidate folders (folder not listed whole; its other files were checked one by one)")
        for folder, inside in guarded:
            print(f"  {folder}/  keeps {', '.join(inside[:3])}{' ...' if len(inside) > 3 else ''}")
    print(f"\nplan: {out}  (nothing deleted)")


def apply(args):
    plan = json.load(open(args[0], encoding="utf-8")); root = plan["root"]
    review = "--include-review" in args; log = opt(args, "--log", os.path.join(root, "progress.md"))
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    trash = os.path.join(root, "_to_delete", stamp)
    moved, freed, failed = [], 0, []
    for it in plan["items"]:
        if it["kind"] == "REVIEW" and not review:
            continue
        src = os.path.join(root, it["path"])
        if not os.path.exists(src):
            continue
        dst = os.path.join(trash, it["path"])
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.move(src, dst)
            moved.append(it["path"]); freed += it["bytes"]
        except OSError as e:
            failed.append(f"{it['path']}: {e}")
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"\n## 정리 {stamp}\n- 이동: {len(moved)}개, {human(freed)} → `_to_delete/{stamp}/` (되돌리기: `cleanup.py undo`)\n")
        f.writelines(f"  - {p}\n" for p in moved[:50])
    print(f"moved {len(moved)} items ({human(freed)}) to {trash}")
    for x in failed:
        print(f"[BLOCKED] {x}  -> do not force; give this path to the user")
    print("undo:", f"python cleanup.py undo \"{trash}\"")
    sys.exit(1 if failed else 0)


def undo(args):
    trash = os.path.abspath(args[0]); root = os.path.dirname(os.path.dirname(trash)); n = 0
    for d, _, fns in os.walk(trash, topdown=False):
        for fn in fns:
            src = os.path.join(d, fn); dst = os.path.join(root, os.path.relpath(src, trash))
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.move(src, dst); n += 1
    shutil.rmtree(trash, ignore_errors=True)
    try:
        os.rmdir(os.path.dirname(trash))  # remove _to_delete/ only if now empty
    except OSError:  # other batches still inside: keep the folder
        pass
    print(f"restored {n} files to {root}")


def backup(args):
    src = args[0]; dst = src + ".bak"
    if os.path.isdir(src): shutil.copytree(src, dst, dirs_exist_ok=True)
    else: shutil.copy2(src, dst)
    print(f"backup: {dst}\nrestore: copy \"{dst}\" back to \"{src}\"")


def opt(args, name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default


def main():
    a = sys.argv[1:]
    cmds = {"scan": scan, "apply": apply, "undo": undo, "backup": backup}
    if len(a) < 2 or a[0] not in cmds:
        print(__doc__); sys.exit(2)
    cmds[a[0]](a[1:])


if __name__ == "__main__":
    main()
