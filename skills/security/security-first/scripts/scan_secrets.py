#!/usr/bin/env python3
"""Finish gate: find hardcoded secrets before commit or deploy.

Usage: python scan_secrets.py [repo_dir]
Exit 0 = clean, 1 = findings. Secret values are masked in the output.
"""
import os, re, subprocess, sys

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".wav", ".mp3",
            ".mp4", ".mov", ".woff", ".woff2", ".ttf", ".otf", ".lock", ".dll", ".exe", ".so"}
PATTERNS = [
    ("AWS access key", r"AKIA[0-9A-Z]{16}"),
    ("OpenAI/Anthropic key", r"(?<![A-Za-z0-9])sk-(?:ant-)?(?=[A-Za-z0-9_\-]*\d)[A-Za-z0-9_\-]{20,}"),
    ("GitHub token", r"gh[pousr]_[A-Za-z0-9]{36,}"),
    ("Slack token", r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("Google API key", r"AIza[0-9A-Za-z_\-]{35}"),
    ("Stripe/Toss live key", r"(?:sk|live)_(?:live_)?[A-Za-z0-9]{20,}"),
    ("Private key block", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ("DB URL with password", r"(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?)://[^:\s/]+:[^@\s]{4,}@"),
    ("Assigned secret", r"(?i)(?:api[_-]?key|secret|token|passw(?:or)?d)\w*\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
]
RX = [(n, re.compile(p)) for n, p in PATTERNS]
PLACEHOLDER = re.compile(r"(?i)(xxx|your[_-]|example|placeholder|changeme|<[^>]+>|\$\{)")


def mask(s):
    return s[:6] + "…" + s[-2:] if len(s) > 10 else "…"


def tracked_env_files(root):
    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [f for f in out.splitlines()
            if re.search(r"(^|/)\.env(\.|$)", f) and not f.endswith((".example", ".sample", ".template"))]


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    findings = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if os.path.splitext(fn)[1].lower() in SKIP_EXT:
                continue
            p = os.path.join(dp, fn)
            try:
                with open(p, encoding="utf-8", errors="ignore") as f:
                    for i, line in enumerate(f, 1):
                        if len(line) > 2000:
                            continue
                        for name, rx in RX:
                            m = rx.search(line)
                            if m and not PLACEHOLDER.search(m.group(0)):
                                findings.append((p, i, name, mask(m.group(0))))
            except OSError:  # unreadable file (permissions, broken link): cannot hold a readable secret
                pass
    for f in tracked_env_files(root):
        findings.append((f, 0, ".env file tracked by git", "move to .gitignore"))
    for p, i, name, s in findings:
        print(f"[SECRET] {p}:{i}  {name}  {s}")
    print(f"secrets: {len(findings)}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
