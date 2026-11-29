#!/usr/bin/env python3
"""Measure loudness of audio files with ffmpeg (EBU R128) and check consistency.

Usage: python loudness.py <file|dir> [...] [--target -14] [--tol 1.0] [--max-tp -1.0] [--max-spread 1.0]
  --target      integrated loudness target in LUFS (-14 streaming/shorts, -16 podcast, -23 broadcast)
  --tol         allowed distance from target (LU)
  --max-tp      true-peak ceiling (dBTP)
  --max-spread  allowed LUFS difference between the loudest and quietest file
Exit 0 = all pass, 1 = any failure. Requires ffmpeg on PATH.
"""
import json, os, re, subprocess, sys

EXT = {".wav", ".flac", ".mp3", ".aiff", ".aif", ".m4a", ".ogg", ".mp4", ".mov"}


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
                        "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr else "ffmpeg failed")
    d = json.loads(m.group(0))
    return float(d["input_i"]), float(d["input_tp"]), float(d["input_lra"])


def opt(args, name, default):
    if name in args:
        i = args.index(name); v = float(args[i + 1]); del args[i:i + 2]; return v
    return default


def main():
    args = sys.argv[1:]
    target, tol = opt(args, "--target", -14.0), opt(args, "--tol", 1.0)
    max_tp, max_spread = opt(args, "--max-tp", -1.0), opt(args, "--max-spread", 1.0)
    files = []
    for a in args:
        if os.path.isdir(a):
            files += sorted(os.path.join(a, f) for f in os.listdir(a) if os.path.splitext(f)[1].lower() in EXT)
        else:
            files.append(a)
    if not files:
        print(__doc__); sys.exit(2)
    fail, vals = 0, []
    print(f"{'file':40} {'LUFS':>7} {'TP':>6} {'LRA':>5}  result")
    for f in files:
        try:
            i, tp, lra = measure(f)
        except RuntimeError as e:
            fail += 1; print(f"{os.path.basename(f)[:40]:40}  ERROR {e}"); continue
        vals.append(i)
        why = []
        if abs(i - target) > tol: why.append(f"target {target}±{tol}")
        if tp > max_tp: why.append(f"TP>{max_tp}")
        fail += bool(why)
        print(f"{os.path.basename(f)[:40]:40} {i:7.1f} {tp:6.1f} {lra:5.1f}  {'FAIL ' + ', '.join(why) if why else 'ok'}")
    if len(vals) > 1:
        spread = max(vals) - min(vals)
        ok = spread <= max_spread
        fail += not ok
        print(f"spread: {spread:.1f} LU ({'ok' if ok else f'FAIL > {max_spread}'})")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
