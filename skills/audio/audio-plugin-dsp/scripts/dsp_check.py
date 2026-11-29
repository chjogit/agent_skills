#!/usr/bin/env python3
"""Black-box test bench for an audio plugin / DSP block: generate test signals, render them through the plugin
(in a DAW, a plugin host, or your own test harness), then analyze the renders. Needs numpy only.

Usage:
  python dsp_check.py gen <signals_dir> [--rates 44100,48000,96000] [--sec 1.0]
  python dsp_check.py analyze <signals_dir> <renders_dir> [--reported-latency N | renders_dir/latency.json]
Renders layout:  <renders_dir>/<label>/<rate>/<signal>.wav
  label = bs64, bs512, ... (same settings, different host block sizes; first one is the main render)
          bypass          (plugin bypassed; must null against the input after latency compensation)
Signals: impulse, sweep, sine1k, noise, silence, tail (burst then silence), automation (sine1k while you automate
a parameter from min to max and back, in steps as a host would).

FAIL
  missing        a signal not rendered for a rate (main label)
  invalid        NaN or Inf samples
  latency        measured latency (impulse peak) differs from the reported latency by more than 1 sample
  silence        silence in, not silence out (peak above -120 dBFS): noise floor, dither on silence, self-oscillation
  block-size     renders at different block sizes differ (residual above -90 dB): state reset or per-block logic
  sample-rate    1 kHz gain differs over 0.5 dB, or a band (100 Hz-10 kHz) over 1 dB, between sample rates
  bypass         bypass does not null (residual above -100 dB) or its latency differs from the processed path
  zipper         automating a parameter raises energy above 4 kHz more than 20 dB over the same tone at steady
                 settings (the plugin's own harmonics cancel out; what remains is clicks from parameter steps)
WARN
  over           peaks above 0 dBFS          dc        DC offset above -60 dBFS
  tail           tail still above -100 dBFS after the input stopped
  denormal       subnormal float values in the output (CPU spikes on x86 without flush-to-zero)
  (near-limit values of the FAIL checks are WARN)
Exit 0 = no FAIL, 1 = FAIL.
"""
import json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wavio  # noqa: E402

SIGNALS = ["impulse", "sweep", "sine1k", "noise", "silence", "tail", "automation"]
db = lambda v: 20 * np.log10(max(float(v), 1e-30))
show = lambda v, unit="dB": "silent" if v <= -200 else f"{v:.0f}{unit}"   # -200 dB and below: digital silence


def gen(args):
    out = args[0]
    rates = [int(r) for r in (args[args.index("--rates") + 1].split(",") if "--rates" in args else ["44100", "48000", "96000"])]
    sec = float(args[args.index("--sec") + 1]) if "--sec" in args else 1.0
    rng = np.random.default_rng(7)
    manifest = {"rates": rates, "sec": sec, "signals": {}}
    for sr in rates:
        d = os.path.join(out, str(sr)); os.makedirs(d, exist_ok=True)
        n = int(sr * sec)
        t = np.arange(n) / sr
        fade = np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / (0.01 * sr))
        imp = np.zeros(n); at = int(0.1 * sr); imp[at] = 0.5
        f0, f1 = 20.0, min(20000.0, 0.45 * sr)
        k = np.log(f1 / f0)
        sweep = 0.25 * np.sin(2 * np.pi * f0 * sec / k * (np.exp(t / sec * k) - 1)) * fade
        sine = 0.25 * np.sin(2 * np.pi * 1000 * t) * fade
        noise = rng.standard_normal(n) * 0.1
        tail = np.concatenate([rng.standard_normal(int(0.25 * sr)) * 0.25, np.zeros(n)])
        auto = 0.25 * np.sin(2 * np.pi * 1000 * np.arange(2 * n) / sr)
        for name, x in (("impulse", imp), ("sweep", sweep), ("sine1k", sine), ("noise", noise),
                        ("silence", np.zeros(n)), ("tail", tail), ("automation", auto)):
            wavio.write(os.path.join(d, f"{name}.wav"), x, sr)
        manifest["signals"] = {"impulse": {"at": 0.1}, "sweep": {"f0": f0, "f1": "min(20000, 0.45*rate)"},
                               "sine1k": {"dbfs": -12}, "noise": {"rms_dbfs": -20}, "silence": {}, "tail": {"burst_sec": 0.25},
                               "automation": {"note": "sine1k for 2 x sec; automate one parameter min -> max -> min while rendering"}}
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    print(f"signals: {out}/<rate>/{{{','.join(SIGNALS)}}}.wav  rates {rates}")
    print("render each through the plugin into <renders>/<label>/<rate>/<same name>.wav (labels: bs64, bs512, bypass)")


def mono(x):
    return x if x.ndim == 1 else x.mean(axis=1)


def band_response(x, y, sr, f):
    n = 1 << int(np.ceil(np.log2(max(len(x), len(y)))))
    X, Y = np.fft.rfft(x, n), np.fft.rfft(y, n)
    freqs = np.fft.rfftfreq(n, 1 / sr)
    m = (freqs > f * 2 ** (-1 / 6)) & (freqs < f * 2 ** (1 / 6))
    return db(np.sqrt(np.sum(np.abs(Y[m]) ** 2) / max(np.sum(np.abs(X[m]) ** 2), 1e-30)))


def hf_frames(y, sr):
    """Per-frame energy above 4 kHz relative to the frame, in dB (Hann 1024, hop 256)."""
    win, hop = 1024, 256
    w = np.hanning(win)
    hf = np.fft.rfftfreq(win, 1 / sr) > 4000
    out = []
    for s in range(0, len(y) - win, hop):
        spec = np.abs(np.fft.rfft(y[s:s + win] * w)) ** 2
        tot = spec.sum()
        if tot > 1e-12:
            out.append(10 * np.log10(max(spec[hf].sum() / tot, 1e-30)))
    return np.array(out) if out else np.array([-300.0])


def zipper_excess(auto, steady, sr):
    """How far automation raises high-frequency energy above the same tone at steady settings.
    The plugin's own harmonics are in both, so only clicks from parameter steps remain."""
    base = np.median(hf_frames(steady, sr))
    return float(np.max(hf_frames(auto, sr)) - base), float(base)


def analyze(args):
    sig_dir, ren_dir = args[0], args[1]
    reported = None
    if "--reported-latency" in args:
        reported = int(args[args.index("--reported-latency") + 1])
    elif os.path.isfile(os.path.join(ren_dir, "latency.json")):
        reported = json.load(open(os.path.join(ren_dir, "latency.json")))
    rates = sorted(int(r) for r in os.listdir(sig_dir) if r.isdigit())
    labels = sorted(l for l in os.listdir(ren_dir) if os.path.isdir(os.path.join(ren_dir, l)))
    bs = sorted((l for l in labels if l.startswith("bs")), key=lambda l: int(l[2:]) if l[2:].isdigit() else 0)
    main = bs[0] if bs else next((l for l in labels if l != "bypass"), None)
    fails, warns = [], []
    F, W = fails.append, warns.append
    if not main:
        print("no renders found"); sys.exit(1)

    def load(label, sr, name):
        p = os.path.join(ren_dir, label, str(sr), f"{name}.wav")
        if not os.path.isfile(p):
            return None
        y, r = wavio.read(p)
        if r != sr:
            F(f"invalid: {label}/{sr}/{name}.wav is {r} Hz")
        return mono(y)

    inputs = {(sr, n): wavio.read(os.path.join(sig_dir, str(sr), f"{n}.wav"))[0] for sr in rates for n in SIGNALS
              if os.path.isfile(os.path.join(sig_dir, str(sr), f"{n}.wav"))}
    gains, bands, lat_of = {}, {}, {}
    print(f"main render: {main}   labels: {labels}")
    print(f"{'rate':>6} {'latency':>8} {'gain@1k':>8} {'silence':>9} {'tail':>8} {'zipper+':>8} {'denormal':>8}")
    for sr in rates:
        outs = {n: load(main, sr, n) for n in SIGNALS}
        for n, y in outs.items():
            if y is None:
                F(f"missing: {main}/{sr}/{n}.wav")
                continue
            if not np.all(np.isfinite(y)):
                F(f"invalid: {main}/{sr}/{n}.wav has {int(np.sum(~np.isfinite(y)))} NaN/Inf samples")
                outs[n] = y = np.nan_to_num(y)
            if np.max(np.abs(y)) > 1.0:
                W(f"over: {sr}/{n} peaks at {db(np.max(np.abs(y))):+.1f} dBFS")
        row = {}
        if outs["impulse"] is not None:
            at = int(np.argmax(np.abs(inputs[(sr, "impulse")])))
            lat_of[sr] = int(np.argmax(np.abs(outs["impulse"]))) - at
            row["latency"] = lat_of[sr]
            rep = reported.get(str(sr), reported.get("default")) if isinstance(reported, dict) else reported
            if rep is not None and abs(lat_of[sr] - int(rep)) > 1:
                F(f"latency: {sr} Hz measures {lat_of[sr]} samples, plugin reports {rep}; the host will misalign tracks")
        if outs["sine1k"] is not None:
            x, y = inputs[(sr, "sine1k")], outs["sine1k"]
            mid = slice(len(x) // 4, 3 * len(x) // 4)
            gains[sr] = db(np.sqrt(np.mean(y[mid] ** 2)) / np.sqrt(np.mean(x[mid] ** 2)))
            row["gain"] = gains[sr]
            if abs(np.mean(y)) > 1e-3:
                W(f"dc: {sr} Hz output DC offset {db(abs(np.mean(y))):.0f} dBFS")
        if outs["silence"] is not None:
            pk = db(np.max(np.abs(outs["silence"])) if np.any(outs["silence"]) else 0)
            row["silence"] = pk
            if pk > -120:
                F(f"silence: {sr} Hz silence in gives {pk:.0f} dBFS out (noise, dither on silence or self-oscillation)")
        if outs["tail"] is not None:
            y = outs["tail"]
            last = y[-int(0.25 * sr):]
            row["tail"] = db(np.sqrt(np.mean(last ** 2)))
            if row["tail"] > -100:
                W(f"tail: {sr} Hz still {row['tail']:.0f} dBFS 1 s after the input stopped")
        den = sum(int(np.sum((np.abs(y) > 0) & (np.abs(y.astype(np.float32)) < np.finfo(np.float32).tiny))) for y in outs.values() if y is not None)
        row["denormal"] = den
        if den:
            W(f"denormal: {sr} Hz {den} subnormal samples (flush to zero, or add a tiny offset in feedback paths)")
        if outs["automation"] is not None and outs["sine1k"] is not None:
            row["zipper"], base = zipper_excess(outs["automation"], outs["sine1k"], sr)
            if row["zipper"] > 20:
                F(f"zipper: {sr} Hz automation raises energy above 4 kHz by {row['zipper']:.0f} dB over steady settings (clicks at parameter steps); smooth per sample")
            elif row["zipper"] > 6:
                W(f"zipper: {sr} Hz automation raises energy above 4 kHz by {row['zipper']:.0f} dB")
        if outs["sweep"] is not None:
            bands[sr] = {f: band_response(inputs[(sr, "sweep")], outs["sweep"], sr, f) for f in (100, 1000, 5000, 10000) if f < 0.4 * sr}
        fmt = lambda k, spec: (spec.format(row[k]) if k in row else "-")
        print(f"{sr:>6} {fmt('latency', '{:>8d}'):>8} {fmt('gain', '{:+.2f}dB'):>8} {show(row['silence'], 'dBFS') if 'silence' in row else '-':>9} {show(row['tail']) if 'tail' in row else '-':>8} {(f"+{row['zipper']:.0f}dB" if row['zipper'] >= 0 else f"{row['zipper']:.0f}dB") if 'zipper' in row else '-':>8} {row.get('denormal', 0):>8}")

    # sample-rate invariance
    if len(gains) > 1:
        spread = max(gains.values()) - min(gains.values())
        if spread > 0.5: F(f"sample-rate: 1 kHz gain differs {spread:.2f} dB across rates { {k: round(float(v), 2) for k, v in gains.items()} }")
        elif spread > 0.1: W(f"sample-rate: 1 kHz gain differs {spread:.2f} dB across rates")
    if len(bands) > 1:
        for f in (100, 1000, 5000, 10000):
            vals = {sr: b[f] for sr, b in bands.items() if f in b}
            if len(vals) > 1:
                spread = max(vals.values()) - min(vals.values())
                if spread > 1: F(f"sample-rate: {f} Hz response differs {spread:.1f} dB across rates { {k: round(float(v), 1) for k, v in vals.items()} } (coefficients not derived from the sample rate?)")
                elif spread > 0.25: W(f"sample-rate: {f} Hz response differs {spread:.2f} dB across rates")

    # block-size invariance
    for other in bs[1:]:
        worst = (-1e9, "-")
        for sr in rates:
            for n in SIGNALS:
                if n == "automation":
                    continue
                a, b = load(main, sr, n), load(other, sr, n)
                if a is None or b is None:
                    continue
                m = min(len(a), len(b))
                ref = np.max(np.abs(inputs[(sr, n)])) or 1.0          # silent input: compare in dBFS
                r = db(np.max(np.abs(a[:m] - b[:m])) / ref)
                worst = max(worst, (r, f"{sr}/{n}"))
        print(f"block size {main} vs {other}: worst residual {show(worst[0])} ({worst[1]})")
        if worst[0] > -90:
            F(f"block-size: {main} and {other} differ by {worst[0]:.0f} dB at {worst[1]} (state reset or per-block processing)")
            W("zipper: not measurable yet; the steady render already has block-boundary discontinuities. Re-run after fixing block-size")

    # bypass null
    if "bypass" in labels:
        for sr in rates:
            imp = load("bypass", sr, "impulse")
            if imp is None:
                continue
            bl = int(np.argmax(np.abs(imp))) - int(np.argmax(np.abs(inputs[(sr, "impulse")])))
            if sr in lat_of and bl != lat_of[sr]:
                F(f"bypass: {sr} Hz bypass latency {bl} differs from processed latency {lat_of[sr]} (clicks and phase jumps when toggling)")
            worst = (-1e9, "-")
            for n in ("sweep", "sine1k", "noise"):
                y = load("bypass", sr, n)
                if y is None:
                    continue
                x = inputs[(sr, n)]
                if bl > 0:
                    y = y[bl:]
                m = min(len(x), len(y))
                r = db(np.sqrt(np.mean((y[:m] - x[:m]) ** 2)) / max(np.sqrt(np.mean(x[:m] ** 2)), 1e-12))
                worst = max(worst, (r, n))
            print(f"bypass {sr}: latency {bl}, null residual {show(worst[0])} ({worst[1]})")
            if worst[0] > -100:
                F(f"bypass: {sr} Hz bypass does not null ({worst[0]:.0f} dB at {worst[1]}); bypass must pass the input through, delayed by the reported latency")

    for w in dict.fromkeys(warns):
        print(f"[WARN] {w}")
    for f in dict.fromkeys(fails):
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(set(fails))} fail, {len(set(warns))} warn)")
    sys.exit(1 if fails else 0)


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("gen", "analyze") or (args[0] == "analyze" and len(args) < 3):
        print(__doc__); sys.exit(2)
    (gen if args[0] == "gen" else analyze)(args[1:])


if __name__ == "__main__":
    main()
