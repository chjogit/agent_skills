#!/usr/bin/env python3
"""Typed video edits that build the ffmpeg command for you, refuse to overwrite inputs, and check the result.

Usage:
  python ff.py probe <in>                                          duration, size, fps, codecs, audio, as one line
  python ff.py cut <in> --from 12.5 --to 40 --out clip.mp4 [--accurate]
  python ff.py fit <in> --aspect 9:16 [--mode pad|crop|blur] [--width 1080] --out vertical.mp4
  python ff.py loudnorm <in> [--target -14] [--tp -1] --out mastered.mp4   two-pass EBU R128
  python ff.py burn <in> --subs subs.srt [--font-size 56] [--margin-v 160] --out captioned.mp4
  python ff.py silence <in> [--db -35] [--min 0.6]                  list silent spans (for jump cuts)
  python ff.py thumb <in> --at 14.2 [--width 1080] --out thumb.jpg   one frame as a still (thumbnail)
  python ff.py selftest                                            make a 3 s test clip and run every edit on it
Every edit prints the ffmpeg command it ran, then probes the output and compares it with what was asked
(duration, frame size, loudness). Nothing goes through a shell. --overwrite is needed to replace an existing file,
and an output that is one of the inputs is always refused.
Exit 0 = done and the output matches, 1 = ffmpeg failed or the output does not match, 2 = usage.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


def die(msg, code=2):
    print(msg)
    sys.exit(code)


def run(cmd, show=True):
    if show:
        print("$ " + " ".join(c if re.match(r"^[\w./:=,+-]+$", c) else repr(c) for c in cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        tail = " | ".join(r.stderr.strip().splitlines()[-3:])
        die(f"[FAIL] ffmpeg exit {r.returncode}: {tail}", 1)
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path], show=False)
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), {})
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    return {"duration": round(float(d["format"].get("duration", 0)), 2), "width": v.get("width"),
            "height": v.get("height"), "fps": round(int(num) / int(den), 2) if int(den) else 0,
            "vcodec": v.get("codec_name"), "acodec": a.get("codec_name"), "channels": a.get("channels")}


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
            show=False)
    # newer ffmpeg prints more log lines after the JSON block, so decode only the object itself
    return json.JSONDecoder().raw_decode(r.stderr[r.stderr.rindex("{"):])[0]


def opts(args, spec):
    out = {}
    for name, default in spec.items():
        if name in args:
            i = args.index(name)
            out[name] = True if default is False else args[i + 1]
            del args[i:i + (1 if default is False else 2)]
        else:
            out[name] = default
    return out


def target(o, inp):
    out = o["--out"]
    if not out:
        die("--out is required")
    if os.path.abspath(out) == os.path.abspath(inp):
        die("[FAIL] output is the input; choose another --out", 1)
    if os.path.exists(out) and not o.get("--overwrite"):
        die(f"[FAIL] {out} exists; pass --overwrite to replace it", 1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    return out


def verify(out, want):
    got = probe(out)
    bad = []
    if "duration" in want and abs(got["duration"] - want["duration"]) > max(0.1, want["duration"] * 0.02):
        bad.append(f"duration {got['duration']} s, asked {want['duration']} s")
    if "size" in want and (got["width"], got["height"]) != want["size"]:
        bad.append(f"size {got['width']}x{got['height']}, asked {want['size'][0]}x{want['size'][1]}")
    print(f"out {out}: {got['duration']} s  {got['width']}x{got['height']}  {got['fps']} fps  "
          f"{got['vcodec']}/{got['acodec']}")
    for b in bad:
        print(f"[FAIL] {b}")
    return not bad


def even(x):
    return int(x) // 2 * 2


def main(argv):
    if not argv or not shutil.which("ffmpeg"):
        die(__doc__ if argv else __doc__)
    op, args = argv[0], argv[1:]
    if op == "selftest":
        return selftest()
    if not args or not os.path.exists(args[0]):
        die(__doc__)
    inp = args.pop(0)
    if op == "probe":
        print("  ".join(f"{k} {v}" for k, v in probe(inp).items()))
        return True
    if op == "silence":
        o = opts(args, {"--db": "-35", "--min": "0.6"})
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", inp, "-af",
                 f"silencedetect=noise={o['--db']}dB:d={o['--min']}", "-f", "null", "-"])
        starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
        ends = re.findall(r"silence_end: ([\d.]+)", r.stderr)
        for s, e in zip(starts, ends + [str(probe(inp)["duration"])] * (len(starts) - len(ends))):
            print(f"silence {float(s):.2f} - {float(e):.2f}  ({float(e) - float(s):.2f} s)")
        print(f"{len(starts)} silent span(s) at {o['--db']} dB, {o['--min']} s or longer")
        return True
    o = opts(args, {"--out": None, "--overwrite": False, "--from": "0", "--to": None, "--accurate": False,
                    "--aspect": "9:16", "--mode": "pad", "--width": "1080", "--target": "-14", "--tp": "-1",
                    "--subs": None, "--font-size": "56", "--margin-v": "160", "--at": None})
    if args:
        die(f"unknown option(s): {' '.join(args)}")
    out = target(o, inp)
    src = probe(inp)
    y = ["-y"] if o["--overwrite"] else ["-n"]
    if op == "cut":
        start, end = float(o["--from"]), float(o["--to"] or src["duration"])
        if not 0 <= start < end <= src["duration"] + 0.05:
            die(f"[FAIL] --from/--to outside 0-{src['duration']} s", 1)
        codec = ["-c:v", "libx264", "-crf", "18", "-c:a", "aac"] if o["--accurate"] else ["-c", "copy"]
        run(["ffmpeg", "-hide_banner", *y, "-ss", str(start), "-to", str(end), "-i", inp, *codec, out]
            if not o["--accurate"] else
            ["ffmpeg", "-hide_banner", *y, "-i", inp, "-ss", str(start), "-to", str(end), *codec, out])
        return verify(out, {"duration": round(end - start, 2)})
    if op == "fit":
        aw, ah = (int(x) for x in o["--aspect"].split(":"))
        w = even(o["--width"])
        h = even(w * ah / aw)
        mode = o["--mode"]
        if mode == "pad":
            vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        elif mode == "crop":
            vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
        elif mode == "blur":
            vf = (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20[bg];"
                  f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
        else:
            die("--mode is pad, crop or blur")
        run(["ffmpeg", "-hide_banner", *y, "-i", inp, "-filter_complex" if mode == "blur" else "-vf", vf,
             "-c:v", "libx264", "-crf", "18", "-c:a", "copy", out])
        return verify(out, {"size": (w, h), "duration": src["duration"]})
    if op == "loudnorm":
        m = loudness(inp)
        t, tp = float(o["--target"]), float(o["--tp"])
        af = (f"loudnorm=I={t}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
              f":linear=true")
        vcodec = ["-c:v", "copy"] if src["vcodec"] else []
        run(["ffmpeg", "-hide_banner", *y, "-i", inp, *vcodec, "-af", af, "-ar", "48000", "-c:a", "aac", out])
        ok = verify(out, {"duration": src["duration"]})
        got = loudness(out)
        print(f"loudness {m['input_i']} -> {got['input_i']} LUFS (target {t}), true peak {got['input_tp']} dBTP")
        if abs(float(got["input_i"]) - t) > 1 or float(got["input_tp"]) > tp + 0.5:
            print("[FAIL] loudness or true peak off target")
            return False
        return ok
    if op == "burn":
        if not o["--subs"] or not os.path.exists(o["--subs"]):
            die("--subs file is required")
        subs = o["--subs"].replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        style = f"FontSize={o['--font-size']},MarginV={o['--margin-v']},Outline=2"
        run(["ffmpeg", "-hide_banner", *y, "-i", inp, "-vf", f"subtitles='{subs}':force_style='{style}'",
             "-c:v", "libx264", "-crf", "18", "-c:a", "copy", out])
        return verify(out, {"duration": src["duration"], "size": (src["width"], src["height"])})
    if op == "thumb":
        if o["--at"] is None:
            die("--at <seconds> is required")
        at = float(o["--at"])
        if not 0 <= at < src["duration"]:
            die(f"[FAIL] --at {at} outside 0-{src['duration']} s", 1)
        w = even(o["--width"]) if "--width" in argv else even(src["width"])
        h = even(src["height"] * w / src["width"])
        run(["ffmpeg", "-hide_banner", *y, "-ss", str(at), "-i", inp, "-frames:v", "1",
             "-vf", f"scale={w}:{h}", "-q:v", "2", out])
        return verify(out, {"size": (w, h)})
    die(__doc__)


def selftest():
    tmp, here = tempfile.mkdtemp(prefix="ff-selftest-"), os.getcwd()
    os.chdir(tmp)  # relative names keep the printed commands short and the same on every run
    me = os.path.join(here, __file__) if not os.path.isabs(__file__) else __file__
    clip = "clip.mp4"
    run(["ffmpeg", "-hide_banner", "-n", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=3",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=3:sample_rate=48000", "-af", "volume=-20dB",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", clip], show=False)
    srt = "s.srt"
    open(srt, "w").write("1\n00:00:00,500 --> 00:00:02,000\n음정만 고칩니다\n")
    steps = [["cut", clip, "--from", "0.5", "--to", "2.5", "--accurate", "--out", "cut.mp4"],
             ["fit", clip, "--aspect", "9:16", "--mode", "blur", "--width", "360", "--out", "v.mp4"],
             ["loudnorm", clip, "--target", "-14", "--out", "loud.mp4"],
             ["burn", clip, "--subs", srt, "--out", "cap.mp4"],
             ["thumb", clip, "--at", "1.5", "--width", "320", "--out", "thumb.jpg"]]
    ok = True
    for s in steps:
        print(f"-- {s[0]}")
        ok &= bool(main(s))
    print("-- refuses to write over its input")
    r = subprocess.run([sys.executable, me, "cut", clip, "--to", "1", "--out", clip], capture_output=True, text=True)
    refused = r.returncode == 1 and "output is the input" in r.stdout
    print("refused" if refused else "[FAIL] overwrote the input")
    os.chdir(here)
    shutil.rmtree(tmp)
    print(f"selftest: {'PASS' if ok and refused else 'FAIL'}")
    return ok and refused


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
