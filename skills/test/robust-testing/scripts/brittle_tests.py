#!/usr/bin/env python3
"""Find brittle, implementation-only tests (Python pytest/unittest and JS/TS jest/vitest).

Usage: python brittle_tests.py [tests_dir ...]
Flags a test function/block when:
  - it has no assertion at all
  - its only assertions are call checks (assert_called*, toHaveBeenCalled*)
  - it asserts on private members (obj._x) or snapshot only
  - it uses sleep() for timing (flaky)
Exit 0 = clean, 1 = findings.
"""
import ast, os, re, sys

CALL_ONLY_PY = re.compile(r"assert_(not_)?called|assert_has_calls|assert_any_call|call_count")
JS_TEST = re.compile(r"\b(?:it|test)\s*\(\s*['\"`]([^'\"`]+)['\"`]\s*,\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>\s*\{")
JS_EXPECT = re.compile(r"\.(?:not\.|resolves\.|rejects\.)*(to[A-Z]\w*)\(")


def py_findings(path):
    out = []
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except SyntaxError as e:
        return [f"{path}: cannot parse ({e})"]
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or not node.name.startswith("test"):
            continue
        src = ast.get_source_segment(open(path, encoding="utf-8").read(), node) or ""
        asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
        method_asserts = re.findall(r"\.(assert\w+)\(", src)
        raises = "pytest.raises" in src or "assertRaises" in src
        behavior = [a for a in method_asserts if not CALL_ONLY_PY.search(a)]
        call_only = [a for a in method_asserts if CALL_ONLY_PY.search(a)]
        where = f"{path}:{node.lineno} {node.name}"
        if not asserts and not method_asserts and not raises:
            out.append(f"{where}: no assertion")
        elif call_only and not asserts and not behavior and not raises:
            out.append(f"{where}: only checks that something was called")
        if re.search(r"assert[^\n]*\.\_[a-z]\w*", src):
            out.append(f"{where}: asserts on a private member")
        if re.search(r"\btime\.sleep\(", src):
            out.append(f"{where}: uses time.sleep (flaky, use a fake clock or wait-for)")
    return out


def js_findings(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    out = []
    for m in JS_TEST.finditer(text):
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0); i += 1
        body = text[m.end():i]
        line = text.count("\n", 0, m.start()) + 1
        matchers = JS_EXPECT.findall(body) if "expect(" in body else []
        where = f"{path}:{line} '{m.group(1)[:40]}'"
        if not matchers and "assert" not in body:
            out.append(f"{where}: no assertion")
        elif matchers and all(x.startswith("toHaveBeenCalled") for x in matchers):
            out.append(f"{where}: only checks that something was called")
        elif matchers and all(x.startswith("toMatch") and "Snapshot" in x for x in matchers):
            out.append(f"{where}: snapshot only (add a behavior assertion)")
        if re.search(r"setTimeout\(|sleep\(", body) and "useFakeTimers" not in text:
            out.append(f"{where}: real timers/sleep (flaky)")
    return out


def main():
    roots = sys.argv[1:] or ["tests"]
    findings = []
    for root in roots:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in ("node_modules", ".venv", "dist")]
            for fn in fns:
                p = os.path.join(dp, fn)
                if fn.endswith(".py") and (fn.startswith("test_") or fn.endswith("_test.py")):
                    findings += py_findings(p)
                elif re.search(r"\.(test|spec)\.(js|jsx|ts|tsx|mjs)$", fn):
                    findings += js_findings(p)
    for f in findings:
        print(f"[BRITTLE] {f}")
    print(f"findings: {len(findings)}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
