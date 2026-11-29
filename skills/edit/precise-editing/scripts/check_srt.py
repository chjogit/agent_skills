#!/usr/bin/env python3
"""Check subtitle (.srt) readability and timing.

Usage: python check_srt.py <file.srt> [--video-duration SEC] [--max-cps 17] [--max-chars 42]
Checks: overlaps, out-of-order cues, too short (<0.7s) or too long (>7s) cues,
reading speed (characters per second), line length and line count, cues past the video end.
Korean text is counted per character; 17 cps and 42 chars/line are common defaults
(for vertical shorts, --max-chars 16~20 is safer).
Exit 0 = clean, 1 = errors.
"""
import re, sys

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def sec(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def opt(args, name, default):
    if name in args:
        i = args.index(name); v = float(args[i + 1]); del args[i:i + 2]; return v
    return default


def main():
    args = sys.argv[1:]
    dur = opt(args, "--video-duration", 0)
    max_cps, max_chars = opt(args, "--max-cps", 17), int(opt(args, "--max-chars", 42))
    if not args:
        print(__doc__); sys.exit(2)
    blocks = re.split(r"\n\s*\n", open(args[0], encoding="utf-8-sig").read().strip())
    cues = []
    for b in blocks:
        lines = b.strip().splitlines()
        for k, l in enumerate(lines):
            m = TS.search(l)
            if m:
                g = m.groups()
                cues.append((sec(*g[:4]), sec(*g[4:]), [x for x in lines[k + 1:] if x.strip()]))
                break
    errors = warns = 0
    prev_end = 0
    for n, (a, b, text) in enumerate(cues, 1):
        def err(msg):
            nonlocal errors; errors += 1; print(f"[ERROR] #{n} {a:.2f}s  {msg}")
        def warn(msg):
            nonlocal warns; warns += 1; print(f"[WARN]  #{n} {a:.2f}s  {msg}")
        d = b - a
        if d <= 0: err("end ≤ start")
        if a < prev_end - 0.001: err(f"overlaps previous cue by {prev_end - a:.2f}s")
        if 0 < d < 0.7: warn(f"too short ({d:.2f}s)")
        if d > 7: warn(f"too long ({d:.2f}s)")
        chars = sum(len(re.sub(r"<[^>]+>|\s", "", t)) for t in text)
        if d > 0 and chars / d > max_cps: err(f"too fast to read ({chars / d:.1f} cps > {max_cps})")
        if len(text) > 2: warn(f"{len(text)} lines (max 2)")
        for t in text:
            if len(t) > max_chars: err(f"line too long ({len(t)} > {max_chars}): {t[:20]}…")
        if not text: warn("empty cue")
        if dur and b > dur + 0.05: err(f"ends after video ({b:.2f}s > {dur:.2f}s)")
        prev_end = max(prev_end, b)
    print(f"cues: {len(cues)}, errors: {errors}, warnings: {warns}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
