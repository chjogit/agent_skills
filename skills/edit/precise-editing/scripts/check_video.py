#!/usr/bin/env python3
"""Technical QA for a finished video (shorts by default).

Usage: python check_video.py <video> [--target -14] [--tol 1.0] [--max-tp -1.0] [--aspect 9:16] [--max-sec 60]
Checks: resolution/aspect, frame rate, duration limit, audio present, integrated loudness
and true peak (EBU R128 via ffmpeg loudnorm), silent head/tail longer than 0.5s.
Exit 0 = pass, 1 = fail. Requires ffmpeg and ffprobe.
"""
import json, re, subprocess, sys
from fractions import Fraction


def opt(args, name, default, cast=float):
    if name in args:
        i = args.index(name); v = cast(args[i + 1]); del args[i:i + 2]; return v
    return default


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    args = sys.argv[1:]
    target, tol, max_tp = opt(args, "--target", -14.0), opt(args, "--tol", 1.0), opt(args, "--max-tp", -1.0)
    aspect, max_sec = opt(args, "--aspect", "9:16", str), opt(args, "--max-sec", 60.0)
    if not args:
        print(__doc__); sys.exit(2)
    path = args[0]
    info = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json",
                           "-show_streams", "-show_format", path]).stdout or "{}")
    if not info.get("streams"):
        print("ffprobe could not read the file"); sys.exit(1)
    fails = []
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"].get("duration", 0))
    if v:
        w, h = int(v["width"]), int(v["height"])
        fps = float(Fraction(v.get("avg_frame_rate", "0/1"))) if v.get("avg_frame_rate", "0/0") != "0/0" else 0
        aw, ah = map(int, aspect.split(":"))
        ok = abs(w / h - aw / ah) < 0.01
        print(f"video: {w}x{h}, {fps:.2f} fps, {dur:.2f}s  aspect {'ok' if ok else 'FAIL'}")
        if not ok: fails.append(f"aspect {w}x{h} is not {aspect}")
        if fps and fps < 23.9: fails.append(f"low frame rate {fps:.2f}")
    else:
        fails.append("no video stream")
    if max_sec and dur > max_sec: fails.append(f"duration {dur:.1f}s > {max_sec:.0f}s")
    if not a:
        fails.append("no audio stream")
    else:
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                 "loudnorm=print_format=json", "-vn", "-f", "null", "-"])
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
        if m:
            d = json.loads(m.group(0)); i, tp = float(d["input_i"]), float(d["input_tp"])
            print(f"audio: {i:.1f} LUFS, TP {tp:.1f} dBTP")
            if abs(i - target) > tol: fails.append(f"loudness {i:.1f} LUFS (target {target}±{tol})")
            if tp > max_tp: fails.append(f"true peak {tp:.1f} > {max_tp} dBTP")
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                 "silencedetect=noise=-50dB:d=0.5", "-vn", "-f", "null", "-"])
        starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
        ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
        if starts and starts[0] < 0.05 and ends:
            fails.append(f"silent head {ends[0]:.2f}s (cut it)")
        if starts and (len(ends) < len(starts) or (ends and ends[-1] >= dur - 0.05)):
            fails.append(f"silent tail from {starts[-1]:.2f}s (cut it)")
    for f in fails:
        print(f"[FAIL] {f}")
    print("result:", "FAIL" if fails else "PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
