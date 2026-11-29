"""Host stand-in: renders the test signals through examples/<before|after>/plugin.py the way a DAW would,
block by block, at two block sizes, with parameter automation and bypass. Needs numpy and scipy.
Usage: python examples/render.py <before|after> <signals_dir> <renders_dir> [--blocks 64,512]"""
import importlib.util, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import wavio  # noqa: E402

which, sig_dir, out_dir = sys.argv[1:4]
blocks = [int(b) for b in (sys.argv[sys.argv.index("--blocks") + 1].split(",") if "--blocks" in sys.argv else ["64", "512"])]
spec = importlib.util.spec_from_file_location("plugin", os.path.join(HERE, which, "plugin.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

latency = {}
for rate in sorted(int(r) for r in os.listdir(sig_dir) if r.isdigit()):
    for label, bs, bypass in [(f"bs{b}", b, False) for b in blocks] + [("bypass", blocks[-1], True)]:
        d = os.path.join(out_dir, label, str(rate)); os.makedirs(d, exist_ok=True)
        for f in sorted(os.listdir(os.path.join(sig_dir, str(rate)))):
            x, sr = wavio.read(os.path.join(sig_dir, str(rate), f))
            plug = mod.Plugin(sr)                        # fresh instance per file, like a host after prepareToPlay()
            y = np.zeros_like(x)
            for s in range(0, len(x), bs):
                gain = 1.0
                if f == "automation.wav":                # a dragged control: triangle min -> max -> min in 8 levels,
                    pos = s / len(x)                     # delivered to the plugin once per block, as a host does
                    gain = 0.1 + 0.9 * round(8 * (1 - abs(2 * pos - 1))) / 8
                y[s:s + bs] = plug.process(x[s:s + bs], gain=gain, bypass=bypass)
            wavio.write(os.path.join(d, f), y, sr)
    latency[str(rate)] = mod.Plugin(rate).latency
json.dump(latency, open(os.path.join(out_dir, "latency.json"), "w"))
print(f"rendered {which} -> {out_dir} (labels: {', '.join(f'bs{b}' for b in blocks)}, bypass; reported latency {latency})")
