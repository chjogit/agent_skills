#!/usr/bin/env python3
"""Check the dialogue > music hierarchy and that music ducks under speech, from separate stems.

Usage: python ducking.py --dialogue voice.wav --music music.wav [--min-gap 10] [--min-duck 4]
                         [--speech-gate -40] [--max-below 0.1] [--max-duck 15]
Measures momentary loudness (EBU R128, 400 ms window every 100 ms) of each stem with ffmpeg.
Speech frames are frames where the dialogue stem is above --speech-gate LUFS.
  gap   = dialogue − music during speech (LU). Music must sit at least --min-gap below the voice.
  duck  = music between phrases − music under speech (LU). Music must come down at least --min-duck
          when someone talks; a bed that never moves either masks the voice or is too quiet everywhere.
FAIL: median gap < --min-gap, or duck < --min-duck (when there are ≥1 s of speech and ≥1 s of pauses).
WARN: more than --max-below of speech frames have gap < --min-gap (a phrase the music covers),
      or duck > --max-duck (the music vanishes and pumps back between phrases).
The thresholds are starting points (variables): set them per piece, and listen before you ship.
Exit 0 = pass, 1 = fail, 2 = usage / ffmpeg error. Requires ffmpeg on PATH.
"""
import re
import statistics
import subprocess
import sys

FRAME = re.compile(r"t:\s*([\d.]+).*?M:\s*(-?[\d.]+|-inf|nan)")
SILENCE = -120.0
MIN_FRAMES = 10  # 1 s at 100 ms per frame


def momentary(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-i", path, "-af", "ebur128=framelog=verbose",
                        "-f", "null", "-"], capture_output=True, text=True)
    vals = []
    for line in r.stderr.splitlines():
        m = FRAME.search(line)
        if m:
            v = m.group(2)
            vals.append(SILENCE if v in ("-inf", "nan") else max(float(v), SILENCE))
    if not vals:
        tail = r.stderr.strip().splitlines()[-1:] or ["ffmpeg failed"]
        print(f"cannot measure {path}: {tail[0]}")
        sys.exit(2)
    return vals


def opt(args, name, default, cast=float):
    if name in args:
        i = args.index(name)
        v = cast(args[i + 1])
        del args[i:i + 2]
        return v
    return default


def main():
    args = sys.argv[1:]
    voice_path, music_path = opt(args, "--dialogue", None, str), opt(args, "--music", None, str)
    min_gap, min_duck = opt(args, "--min-gap", 10.0), opt(args, "--min-duck", 4.0)
    gate, max_below = opt(args, "--speech-gate", -40.0), opt(args, "--max-below", 0.1)
    max_duck = opt(args, "--max-duck", 15.0)
    if not voice_path or not music_path:
        print(__doc__)
        sys.exit(2)
    voice, music = momentary(voice_path), momentary(music_path)
    n = min(len(voice), len(music))
    speech = [i for i in range(n) if voice[i] > gate]
    pause = [i for i in range(n) if voice[i] <= gate and music[i] > SILENCE]
    print(f"frames: {n} (100 ms), speech: {len(speech)}, pauses with music: {len(pause)}")
    if len(speech) < MIN_FRAMES:
        print(f"[FAIL] less than 1 s of dialogue above {gate} LUFS; check --speech-gate or the stem")
        sys.exit(1)
    fails = warns = 0
    gaps = [voice[i] - music[i] for i in speech]
    med_gap = statistics.median(gaps)
    below = sum(g < min_gap for g in gaps) / len(gaps)
    print(f"gap (dialogue − music) under speech: median {med_gap:.1f} LU, min {min(gaps):.1f} LU, "
          f"{below:.0%} of speech frames under {min_gap:g} LU")
    if med_gap < min_gap:
        fails += 1
        print(f"[FAIL] hierarchy: music sits only {med_gap:.1f} LU under the voice (need ≥ {min_gap:g})")
    elif below > max_below:
        warns += 1
        print(f"[WARN] hierarchy: {below:.0%} of speech frames are under {min_gap:g} LU (allowed {max_below:.0%})")
    if len(pause) >= MIN_FRAMES:
        under = statistics.median(music[i] for i in speech)
        between = statistics.median(music[i] for i in pause)
        duck = between - under
        print(f"music: {between:.1f} LUFS between phrases, {under:.1f} LUFS under speech → duck {duck:.1f} LU")
        if duck < min_duck:
            fails += 1
            print(f"[FAIL] ducking: music drops only {duck:.1f} LU when someone talks (need ≥ {min_duck:g})")
        elif duck > max_duck:
            warns += 1
            print(f"[WARN] ducking: music drops {duck:.1f} LU (> {max_duck:g}); it disappears and pumps back")
    else:
        print("ducking: not checked (less than 1 s of pauses with music)")
    print(f"result: {'FAIL' if fails else 'PASS'} ({fails} fail, {warns} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
