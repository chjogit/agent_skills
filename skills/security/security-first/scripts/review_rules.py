#!/usr/bin/env python3
"""Line-level review rules for your own code: flag the lines a security reviewer reads first.

Usage: python review_rules.py <file|dir> [...] [--diff BASE] [--fail-on high|medium|low] [--json out.json]
  --diff BASE   only lines added or changed since git ref BASE (e.g. origin/main): review the PR, not the repo
  --json FILE   also write the hits as a findings.json draft (status needs_validation) for findings_check.py
Each hit prints  file:line  SEVERITY  RULE  what is wrong  -> safer form.
A line can be accepted with a trailing comment 'review: ok <reason>'; without a reason it is still reported.
Python (.py) and JavaScript/TypeScript (.js .jsx .ts .tsx .mjs .cjs). Patterns are hints, not proof:
a hit is a line to read, and a reviewer decides whether the input can be attacker-controlled.
Exit 0 = nothing at or above --fail-on (default medium), 1 = hits, 2 = usage.
"""
import json, os, re, subprocess, sys

PY, JS = (".py",), (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs")
DYN = r"(?:f[\"']|[\"'][^\"']*[\"']\s*(?:%|\+)|\.format\(|\+\s*\w)"  # string built from values
RULES = [
    # id, extensions, regex, severity, message, safer form
    ("PY-SQL-FORMAT", PY, rf"\.execute(?:many)?\(\s*{DYN}", "high",
     "SQL built from values", "parameters: cur.execute(\"... WHERE x = %s\", [x])"),
    ("PY-EVAL", PY, r"(?<![\w.])(?:eval|exec)\(", "high",
     "eval/exec runs text as code", "ast.literal_eval for literals, or a lookup table"),
    ("PY-SHELL", PY, rf"subprocess\.\w+\(\s*{DYN}.*shell\s*=\s*True|os\.(?:system|popen)\(\s*{DYN}", "high",
     "shell command built from values", "subprocess.run([prog, arg, ...]) without shell=True"),
    ("PY-SHELL-VAR", PY, rf"subprocess\.\w+\((?!\s*{DYN}).*shell\s*=\s*True|os\.(?:system|popen)\((?!\s*{DYN})", "medium",
     "command goes through a shell", "a list without shell=True; if the command text is trusted config, say so with 'review: ok'"),
    ("PY-YAML-LOAD", PY, r"yaml\.load\((?!.*Safe)", "high",
     "yaml.load can build arbitrary objects", "yaml.safe_load(...)"),
    ("PY-PICKLE", PY, r"(?:pickle|cPickle|dill|marshal)\.loads?\(|joblib\.load\(", "medium",
     "unpickling runs code from the data", "JSON, or only load files you wrote yourself"),
    ("PY-TLS-OFF", PY, r"verify\s*=\s*False|_create_unverified_context|CERT_NONE", "medium",
     "TLS certificate check turned off", "keep verify on; pass a CA bundle if needed"),
    ("PY-WEAK-HASH", PY, r"(?:md5|sha1)\(.*(?:pass|pwd|\bpw\b|secret)|(?:pass|pwd|\bpw\b|secret).*(?:md5|sha1)\(", "high",
     "fast hash used for a password", "argon2 / bcrypt / hashlib.scrypt, or the framework's hasher"),
    ("PY-RANDOM-TOKEN", PY, r"random\.\w+\(.*(?:token|secret|otp|nonce|password|key)|(?:token|secret|otp|nonce|password)\w*\s*=.*random\.\w+\(",
     "medium", "random is predictable", "secrets.token_urlsafe() / secrets.randbelow()"),
    ("PY-MKTEMP", PY, r"tempfile\.mktemp\(", "low", "race between name and file", "tempfile.mkstemp() / NamedTemporaryFile"),
    ("PY-NO-TIMEOUT", PY, r"requests\.(?:get|post|put|patch|delete|head)\((?!.*timeout)[^()]*(?:\([^()]*\)[^()]*)*\)\s*(?:#.*)?$",
     "low", "request without a timeout can hang a worker", "requests.get(url, timeout=10)"),
    ("JS-HTML-SINK", JS, r"\.(?:innerHTML|outerHTML)\s*[+]?=\s*(?![\"'`]{2}\s*;?\s*$)|insertAdjacentHTML\(|document\.write\(", "medium",
     "HTML built from values (XSS)", "textContent, or sanitise with DOMPurify first"),
    ("JS-REACT-HTML", JS, r"dangerouslySetInnerHTML", "medium",
     "raw HTML into React", "render text, or sanitise the HTML first"),
    ("JS-EVAL", JS, r"(?<![\w.])eval\(|new Function\(|set(?:Timeout|Interval)\(\s*[\"'`]", "high",
     "string runs as code", "pass a function, parse with JSON.parse"),
    ("JS-SQL-TEMPLATE", JS, r"\.(?:query|execute|raw|\$queryRawUnsafe)\(\s*(?:`[^`]*\$\{|[\"'][^\"']*[\"']\s*\+)", "high",
     "SQL built from values", "placeholders: query('... WHERE x = $1', [x])"),
    ("JS-SHELL", JS, r"(?<![\w.])exec(?:Sync)?\(\s*(?:`[^`]*\$\{|[\"'][^\"']*[\"']\s*\+)", "high",
     "command string built from values", "execFile(prog, [args]) / spawn without shell"),
    ("JS-TLS-OFF", JS, r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*[\"']?0", "medium",
     "TLS certificate check turned off", "keep it on; add the CA with the ca option"),
    ("JS-JWT-NONE", JS, r"algorithms\s*:\s*\[[^\]]*[\"']none[\"']|jwt\.decode\(", "high",
     "token accepted without a verified signature", "jwt.verify(token, key, { algorithms: ['HS256'] })"),
    ("JS-WEAK-RANDOM", JS, r"Math\.random\(\).*(?:token|secret|otp|nonce|password|key)|(?:token|secret|otp|nonce|password)\w*\s*=.*Math\.random\(",
     "medium", "Math.random is predictable", "crypto.randomUUID() / crypto.getRandomValues()"),
    ("ANY-CORS-STAR", PY + JS, r"Access-Control-Allow-Origin[\"']?\s*[,:=]\s*[\"']\*|CORS_ALLOW_ALL_ORIGINS\s*=\s*True|origin\s*:\s*[\"']\*[\"']",
     "low", "any site may read responses", "list the allowed origins"),
]
RULES = [(i, ext, re.compile(rx), sev, msg, fix) for i, ext, rx, sev, msg, fix in RULES]
RANK = {"low": 1, "medium": 2, "high": 3}
OK = re.compile(r"(?:#|//)\s*review:\s*ok\b(.*)$", re.I)
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}


def files(paths):
    for p in paths:
        if os.path.isdir(p):
            for d, dns, fns in os.walk(p):
                dns[:] = [x for x in dns if x not in SKIP_DIRS]
                for f in sorted(fns):
                    if f.endswith(PY + JS):
                        yield os.path.join(d, f)
        elif p.endswith(PY + JS):
            yield p


def changed_lines(base, paths):
    """{path: set(line numbers)} for lines added since base."""
    r = subprocess.run(["git", "diff", "-U0", "--no-color", base, "--", *paths], capture_output=True, text=True)
    if r.returncode:
        print(f"git diff {base} failed: {r.stderr.strip()}"); sys.exit(2)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    out, cur = {}, None
    for line in r.stdout.splitlines():
        if line.startswith("+++ "):
            cur = None if line.endswith("/dev/null") else os.path.relpath(os.path.join(top, line[6:]))
        elif line.startswith("@@") and cur:
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start, n = int(m.group(1)), int(m.group(2) or 1)
            out.setdefault(cur, set()).update(range(start, start + n))
    return out


def scan(path, only=None):
    hits = []
    ext = os.path.splitext(path)[1]
    for n, raw in enumerate(open(path, encoding="utf-8", errors="ignore"), 1):
        if only is not None and n not in only:
            continue
        line = raw.rstrip("\n")
        s = line.strip()
        if not s or s.startswith(("#", "//", "*", "/*")):
            continue
        ok = OK.search(line)
        code = line[:ok.start()] if ok else line
        for rid, exts, rx, sev, msg, fix in RULES:
            if ext in exts and rx.search(code):
                if ok and ok.group(1).strip():
                    continue
                note = " (review: ok without a reason)" if ok else ""
                hits.append({"file": path, "line": n, "rule": rid, "severity": sev, "message": msg + note,
                             "fix": fix, "evidence": s[:160]})
    return hits


def main():
    args = sys.argv[1:]
    def opt(name, default=None):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    base, fail_on, out_json = opt("--diff"), opt("--fail-on", "medium"), opt("--json")
    if not args or fail_on not in RANK:
        print(__doc__); sys.exit(2)
    only = changed_lines(base, args) if base else None
    hits, n_files = [], 0
    me = os.path.abspath(__file__)
    for f in files(args):
        rel = os.path.relpath(f)
        if os.path.abspath(f) == me:
            continue  # the rule table quotes every pattern
        if only is not None and rel not in only:
            continue
        n_files += 1
        hits += scan(f, only.get(rel) if only is not None else None)
    hits.sort(key=lambda h: (-RANK[h["severity"]], h["file"], h["line"]))
    for h in hits:
        print(f"{os.path.relpath(h['file'])}:{h['line']}  {h['severity'].upper():6}  {h['rule']}  {h['message']}  -> {h['fix']}")
    if out_json:
        draft = {"scope": " ".join(args) + (f" (lines changed since {base})" if base else ""),
                 "authorization": "", "findings": [
            {"id": f"R{i}", "title": f"{h['rule']}: {h['message']}", "file": os.path.relpath(h["file"]),
             "line": h["line"], "evidence": h["evidence"], "status": "needs_validation", "found_by": "review_rules.py",
             "unresolved": "can an attacker control the value on this line?", "fix": h["fix"]}
            for i, h in enumerate(hits, 1)]}
        json.dump(draft, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"draft written to {out_json}: fill in authorization, likelihood, impact, severity")
    bad = [h for h in hits if RANK[h["severity"]] >= RANK[fail_on]]
    by = {s: sum(h["severity"] == s for h in hits) for s in ("high", "medium", "low")}
    print(f"files: {n_files}, hits: {len(hits)} (high {by['high']}, medium {by['medium']}, low {by['low']})  "
          f"result: {'FAIL' if bad else 'PASS'} (fail on {fail_on}+)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
