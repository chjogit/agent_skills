#!/usr/bin/env python3
"""Readability and silent-failure check for Python code, plus a behaviour-preservation check for refactors.

Usage:
  python code_health.py <file.py | folder> [...] [--max-lines 40] [--max-depth 3] [--max-args 5]
  python code_health.py same "<command before>" "<command after>" [--runs 1]
      Runs both commands and compares stdout and exit code. A refactor must not change behaviour.

FAIL
  silent-failure  bare `except:`, or `except Exception` that only passes / continues (WARN if a # reason is written)
  long-function   function body over 2x --max-lines
  deep-nesting    if/for/while/try/with nested over --max-depth + 1
  same            refactor changed stdout or exit code
WARN
  long-function   over --max-lines        deep-nesting   at --max-depth + 1
  many-args       over --max-args         vague-name     data, tmp, obj, proc, do_*, handle_*, single letters outside loops
  catch-all       `except Exception` that does not re-raise or log
  silent-failure  a specific exception ignored (pass) without a `# reason` comment
  magic-number    numeric literals other than 0, 1, -1, 2, 100 used inline in conditions or arithmetic (3+ per function)
Exit 0 = no FAIL, 1 = FAIL.
"""
import ast, os, subprocess, sys

VAGUE = {"data", "tmp", "temp", "obj", "val", "res", "ret", "info", "stuff", "thing", "foo", "bar", "proc", "process_data", "do_it", "handle", "manager", "helper", "util"}
LOOP_OK = {"i", "j", "k", "n", "x", "y", "z", "_", "e", "f", "p", "q", "t", "w", "h"}
NEST = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)


def depth(node, d=0):
    best = d
    elif_chain = isinstance(node, ast.If) and len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If)
    for ch in ast.iter_child_nodes(node):
        if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        same_level = elif_chain and ch is node.orelse[0]          # `elif` reads as one level, not one deeper
        best = max(best, depth(ch, d if same_level else d + 1 if isinstance(ch, NEST) else d))
    return best


def silent(handler):
    body = [b for b in handler.body if not (isinstance(b, ast.Expr) and isinstance(getattr(b, "value", None), ast.Constant))]
    return all(isinstance(b, (ast.Pass, ast.Continue)) for b in body) or not body


def logs_or_raises(handler):
    for n in ast.walk(handler):
        if isinstance(n, ast.Raise):
            return True
        if isinstance(n, ast.Call):
            name = getattr(n.func, "attr", getattr(n.func, "id", ""))
            if name in ("print", "warning", "warn", "error", "exception", "critical", "log", "info", "debug"):
                return True
    return False


def check_file(path, opt, fails, warns):
    try:
        src = open(path, encoding="utf-8").read()
        lines = src.splitlines()
        tree = ast.parse(src, path)
    except SyntaxError as e:
        fails.append(f"{path}:{e.lineno}: syntax error: {e.msg}"); return
    rel = os.path.relpath(path)
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            where = f"{rel}:{node.lineno}"
            catch_all = isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException")
            span = lines[node.lineno - 1:(node.end_lineno or node.lineno)]
            reason = any("#" in l for l in span)          # a written reason why ignoring is safe
            if node.type is None:
                fails.append(f"{where}: silent-failure: bare `except:` catches everything, including typos and Ctrl+C")
            elif silent(node) and catch_all:
                (warns if reason else fails).append(f"{where}: silent-failure: `except {node.type.id}` swallows every error"
                                                    + (" (reason given; narrow the exception if you can)" if reason else "; name the exception you expect"))
            elif silent(node) and not reason:
                warns.append(f"{where}: silent-failure: expected error ignored without a reason; add `# why it is safe` or handle it")
            elif catch_all and not logs_or_raises(node):
                warns.append(f"{where}: catch-all: `except {node.type.id}` without logging or re-raising")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            where = f"{rel}:{node.lineno} {node.name}()"
            length = (node.end_lineno or node.lineno) - node.lineno
            if length > 2 * opt["--max-lines"]:
                fails.append(f"{where}: long-function: {length} lines (split by the steps it performs)")
            elif length > opt["--max-lines"]:
                warns.append(f"{where}: long-function: {length} lines")
            dp = depth(node)
            if dp > opt["--max-depth"] + 1:
                fails.append(f"{where}: deep-nesting: {dp} levels (return early, extract the inner loop)")
            elif dp > opt["--max-depth"]:
                warns.append(f"{where}: deep-nesting: {dp} levels")
            args = [a.arg for a in node.args.args + node.args.kwonlyargs if a.arg not in ("self", "cls")]
            if len(args) > opt["--max-args"]:
                warns.append(f"{where}: many-args: {len(args)} parameters (group them)")
            if node.name.lower() in VAGUE or node.name.startswith(("do_", "handle_")) or (len(node.name) <= 2 and node.name != "_"):
                warns.append(f"{where}: vague-name: '{node.name}' does not say what it returns or does")
            loop_targets = {t.id for n in ast.walk(node) if isinstance(n, (ast.For, ast.comprehension)) for t in ast.walk(n.target) if isinstance(t, ast.Name)}
            for n in ast.walk(node):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                    if n.id in loop_targets and len(n.id) == 1:
                        continue
                    if n.id in VAGUE or (len(n.id) == 1 and n.id not in LOOP_OK):
                        warns.append(f"{rel}:{n.lineno} {node.name}(): vague-name: variable '{n.id}'")
            magic = [n for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)
                     and n.value not in (0, 1, -1, 2, 100, 0.0, 1.0)]
            parents = {c: p for p in ast.walk(node) for c in ast.iter_child_nodes(p)}
            inline = [m for m in magic if isinstance(parents.get(m), (ast.BinOp, ast.Compare, ast.AugAssign, ast.UnaryOp))]
            if len(inline) >= 3:
                warns.append(f"{where}: magic-number: {len(inline)} unnamed numbers ({', '.join(str(m.value) for m in inline[:4])}); name them")


def same(args):
    runs = 1
    if "--runs" in args:
        i = args.index("--runs"); runs = int(args[i + 1]); del args[i:i + 2]
    a, b = args[:2]
    ok = True
    for r in range(runs):
        ra = subprocess.run(a, shell=True, capture_output=True, text=True)
        rb = subprocess.run(b, shell=True, capture_output=True, text=True)
        print(f"before: exit {ra.returncode}, stdout {len(ra.stdout)} chars   after: exit {rb.returncode}, stdout {len(rb.stdout)} chars")
        if ra.returncode != rb.returncode:
            print(f"[FAIL] same: exit code changed {ra.returncode} -> {rb.returncode}"); ok = False
        if ra.stdout != rb.stdout:
            la, lb = ra.stdout.splitlines(), rb.stdout.splitlines()
            k = next((i for i in range(max(len(la), len(lb))) if (la[i:i + 1] != lb[i:i + 1])), 0)
            print(f"[FAIL] same: stdout differs at line {k + 1}: {la[k:k + 1]} -> {lb[k:k + 1]}"); ok = False
        if ra.stderr != rb.stderr:
            print(f"[INFO] stderr differs (warnings may be new on purpose):\n  after: {rb.stderr.strip()[:200]}")
    print("result:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


def main():
    args = sys.argv[1:]
    if args[:1] == ["same"]:
        same(args[1:])
    opt = {"--max-lines": 40, "--max-depth": 3, "--max-args": 5}
    for k in opt:
        if k in args:
            i = args.index(k); opt[k] = int(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    fails, warns = [], []
    for a in args:
        files = [a] if os.path.isfile(a) else [os.path.join(d, f) for d, dns, fns in os.walk(a)
                                               if not any(x in d for x in ("/.git", "node_modules", "/.venv", "__pycache__"))
                                               for f in fns if f.endswith(".py")]
        for f in sorted(files):
            check_file(f, opt, fails, warns)
    for w in dict.fromkeys(warns):
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(set(warns))} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
