#!/usr/bin/env python3
"""Cut a long command log down to what decides the next step, before an agent reads it. Standard library only.

Usage: python trim_log.py <log file | -> [--context 3] [--max-lines 80] [--keep REGEX ...]
       some_command 2>&1 | python trim_log.py -
Keeps: error / failure / traceback blocks (with --context lines around them), warnings once per distinct
message, summary lines (passed, failed, total, exit code, elapsed), and lines matching --keep.
Drops: ANSI colour codes, progress bars and spinners, passing-test lines, exact and near repeats (counted as ×N).
Last line: 'kept K of N lines, ~T1 -> ~T2 tokens' (estimated: 4 characters = 1 token).
Exit 0 = trimmed output fits --max-lines, 1 = it still does not (raise --max-lines or add --keep), 2 = usage.
"""
import re
import sys

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\r")
BAD = re.compile(r"\b(error|errors|failed|failure|fail|exception|traceback|panic|fatal|assert(ion)?error|"
                 r"segmentation fault|undefined reference|cannot find|not found|denied|timed? ?out)\b|^E\s|^\s*>\s",
                 re.I)
WARN = re.compile(r"\bwarn(ing)?s?\b|deprecat", re.I)
SUMMARY = re.compile(r"\b(\d+ (passed|failed|errors?|skipped|tests?|warnings?)|tests? run|total:? \d|exit (code|status)"
                     r"|elapsed|finished in|took \d|ran \d+ tests?|ok \(|build (succeeded|failed)|=+ .* =+$)", re.I)
NOISE = re.compile(r"^\s*([#=>\-|/\\.\s]{0,4}\d{1,3}%|\[?[#=>\- ]{10,}\]?|[⠁-⣿]|downloading|resolving|fetching)",
                   re.I)
PASS = re.compile(r"\b(PASSED|ok|✓|✔)\s*(\[\s*\d+%\])?\s*$|^\s*(✓|✔)", re.I)


def shape(line):
    """Line with numbers and hex ids blanked, to spot near repeats."""
    return re.sub(r"0x[0-9a-f]+|\d+", "#", line.strip().lower())


def main():
    args = sys.argv[1:]
    context, max_lines, keeps = 3, 80, []
    while "--keep" in args:
        i = args.index("--keep")
        keeps.append(re.compile(args[i + 1]))
        del args[i:i + 2]
    for flag in ("--context", "--max-lines"):
        if flag in args:
            i = args.index(flag)
            val = int(args[i + 1])
            del args[i:i + 2]
            context, max_lines = (val, max_lines) if flag == "--context" else (context, val)
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    raw = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8", errors="replace").read()
    lines = [ANSI.sub("", ln).rstrip() for ln in raw.splitlines()]
    mark = [False] * len(lines)
    warn_first, warn_count = {}, {}
    for i, ln in enumerate(lines):
        if not ln.strip():
            continue
        if any(k.search(ln) for k in keeps) or SUMMARY.search(ln):
            mark[i] = True
            continue
        if NOISE.search(ln):
            continue
        if BAD.search(ln) and not PASS.search(ln):
            for j in range(max(0, i - context), min(len(lines), i + context + 1)):
                ctx = lines[j]
                if ctx.strip() and not NOISE.search(ctx) and not PASS.search(ctx) and \
                        not (WARN.search(ctx) and not BAD.search(ctx)):
                    mark[j] = True
        elif WARN.search(ln):
            key = re.sub(r"^[\w./-]+:\d+:\s*", "", ln.strip())  # same warning from different lines
            warn_count[key] = warn_count.get(key, 0) + 1
            if key not in warn_first:
                warn_first[key] = i
                mark[i] = True
    for key, i in warn_first.items():
        if warn_count[key] > 1:
            lines[i] += f"   (×{warn_count[key]})"
    out, last, prev, reps = [], -2, None, 0
    for i, ln in enumerate(lines):
        if not mark[i]:
            continue
        if prev is not None and shape(ln) == shape(prev):
            reps += 1
            continue
        if reps:
            out[-1] += f"   (×{reps + 1})"
            reps = 0
        if i > last + 1 and out:
            out.append("…")
        out.append(ln)
        prev, last = ln, i
    if reps:
        out[-1] += f"   (×{reps + 1})"
    for ln in out[:max_lines]:
        print(ln)
    if len(out) > max_lines:
        print(f"… {len(out) - max_lines} more kept lines cut by --max-lines")
    before, after = round(len(raw) / 4), round(sum(len(x) + 1 for x in out[:max_lines]) / 4)
    print(f"kept {min(len(out), max_lines)} of {len(lines)} lines, ~{before} -> ~{after} tokens")
    sys.exit(0 if len(out) <= max_lines else 1)


if __name__ == "__main__":
    main()
