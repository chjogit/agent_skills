#!/usr/bin/env python3
"""Real-time safety lint for audio callbacks in C/C++ (JUCE, VST3 SDK, iPlug2, CLAP, plain C++).

Usage: python rt_lint.py <file | folder> [...] [--callback name ...]
Finds the audio callbacks (processBlock, process(ProcessData&), processReplacing, render, clap process, or names
given with --callback) and the functions they call in the same files (two levels), then checks their bodies.

FAIL (never on the audio thread: they can block or take unbounded time)
  alloc     new / delete / malloc / free / make_unique / make_shared, std::vector or std::string built,
            push_back / emplace_back / resize / reserve / insert, juce::String / Array / HeapBlock created
  lock      std::mutex lock, lock_guard / unique_lock / scoped_lock, CriticalSection / ScopedLock, condition waits
  io        printf / cout / cerr / DBG / Logger, fopen / fstream / juce::File, network
  throw     throw (exceptions allocate and unwind)
  wait      sleep / sleep_for / yield / Thread::sleep
WARN
  denormal  no ScopedNoDenormals / FTZ-DAZ / disableDenormalisedNumberSupport anywhere in the project
  smoothing parameters read in the callback with no smoother (SmoothedValue, LinearSmoothedValue, smoother, ramp)
  latency   lookahead / delay line / FFT / oversampling used but setLatencySamples / getLatencySamples never called
  atomic    parameter or state shared with the UI read without std::atomic / getRawParameterValue / load()
Lines marked `// rt-ok: <reason>` are skipped. Exit 0 = no FAIL, 1 = FAIL.
"""
import os, re, sys

CALLBACKS = r"processBlock|processReplacing|processDoubleReplacing|process|render|processAudio|renderBlock|ProcessReplacing"
SIG = re.compile(rf"\b(?:\w+::)*({CALLBACKS}|%EXTRA%)\s*\(([^;{{}}]*)\)\s*(?:const\s*)?(?:noexcept\s*)?(?:override\s*)?(?:final\s*)?{{", re.S)
RULES = [
    ("alloc", r"\bnew\s+[\w:<]|\bdelete\b|\b(?:malloc|calloc|realloc|free)\s*\(|make_(?:unique|shared)\s*<|std::(?:vector|string|map|unordered_map|list|deque)\s*<?[^;>]*>?\s+\w+\s*[;({=]|\.(?:push_back|emplace_back|resize|reserve|insert|append)\s*\(|\bjuce::(?:String|Array|HeapBlock|OwnedArray)\b(?!\s*&)|\bString\s+\w+\s*[=(;]"),
    ("lock", r"\.lock\s*\(|lock_guard|unique_lock|scoped_lock|\bCriticalSection\b|\bScopedLock\b|\.wait\s*\(|condition_variable"),
    ("io", r"\b(?:printf|fprintf|puts)\s*\(|std::(?:cout|cerr|clog)|\bDBG\s*\(|\bLogger::|\bfopen\s*\(|std::[io]?fstream|\bjuce::File\b|\bFile\s*\(|socket\s*\("),
    ("throw", r"\bthrow\b"),
    ("wait", r"\bsleep\s*\(|sleep_for|this_thread::yield|Thread::sleep"),
]


def strip_comments(code):
    code = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), code, flags=re.S)
    return re.sub(r"//(?!\s*rt-ok).*", "", code)


def body_at(code, start):
    depth, i = 1, start
    while i < len(code) and depth:
        depth += {"{": 1, "}": -1}.get(code[i], 0)
        i += 1
    return code[start:i - 1]


def functions(code, names):
    rx = re.compile(rf"\b(?:\w+::)*({'|'.join(map(re.escape, names))})\s*\([^;{{}}]*\)\s*(?:const\s*)?(?:noexcept\s*)?(?:override\s*)?{{", re.S)
    return [(m.group(1), m.end(), body_at(code, m.end())) for m in rx.finditer(code) if m.group(1)]


def main():
    args = sys.argv[1:]
    extra = []
    while "--callback" in args:
        i = args.index("--callback"); extra.append(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    files = []
    for a in args:
        if os.path.isdir(a):
            for d, dns, fns in os.walk(a):
                dns[:] = [x for x in dns if x not in (".git", "build", "JuceLibraryCode", "third_party", "external", "modules")]
                files += [os.path.join(d, f) for f in fns if f.endswith((".cpp", ".cc", ".cxx", ".h", ".hpp", ".c", ".mm"))]
        else:
            files.append(a)
    srcs = {f: strip_comments(open(f, encoding="utf-8", errors="ignore").read()) for f in sorted(files)}
    allcode = "\n".join(srcs.values())
    sig = re.compile(SIG.pattern.replace("%EXTRA%", "|".join(map(re.escape, extra)) or "__none__"), re.S)
    fails, warns, found = [], [], []
    for f, code in srcs.items():
        for m in sig.finditer(code):
            params = m.group(2)
            if m.group(1) in ("process", "render") and not re.search(r"ProcessData|AudioBuffer|float\s*\*|double\s*\*|clap_process|sample|frames|numSamples|AudioBus", params, re.I):
                continue
            body = body_at(code, m.end())
            line0 = code[:m.start()].count("\n") + 1
            body_line = code[:m.end()].count("\n") + 1           # line of the opening brace: body line 0
            found.append(f"{os.path.relpath(f)}:{line0} {m.group(1)}()")
            # one and two levels of calls into functions defined in these files
            scopes = [(m.group(1), body_line, body, f)]
            called = set(re.findall(r"\b([A-Za-z_]\w*)\s*\(", body)) - {"if", "for", "while", "switch", "return", "sizeof", m.group(1)}
            for level in range(2):
                nxt = set()
                for ff, cc in srcs.items():
                    for name, pos, b in functions(cc, called - {m.group(1)}):
                        scopes.append((name, cc[:pos].count("\n") + 1, b, ff))
                        nxt |= set(re.findall(r"\b([A-Za-z_]\w*)\s*\(", b))
                called = nxt - called - {s[0] for s in scopes}
            seen_scopes = set()
            for name, ln, b, ff in scopes:
                if (ff, ln) in seen_scopes:
                    continue
                seen_scopes.add((ff, ln))
                for i, line in enumerate(b.splitlines()):
                    if "rt-ok" in line:
                        continue
                    for rule, rx in RULES:
                        if re.search(rx, line):
                            fails.append(f"{os.path.relpath(ff)}:{ln + i} {name}(): {rule}: {line.strip()[:70]}")
            # smoothing and atomics: only in the callback itself
            reads = re.findall(r"getParamNormalized|getParameterValue|getRawParameterValue|->load\s*\(|\.load\s*\(|getValue\s*\(\)|[Pp]aram\w*->get\s*\(\)|params?\w*\[\w+\]", body)
            if reads and not re.search(r"SmoothedValue|Smoothed|smoother|smooth\w*|ramp\w*|glide", allcode, re.I):
                warns.append(f"{os.path.relpath(f)}:{line0} {m.group(1)}(): smoothing: parameters read ({len(reads)}x) but no smoother in the project; automation will click")
            for v in set(re.findall(r"\b(m_?\w*(?:gain|drive|mix|cutoff|threshold)\w*)\b", body, re.I)):
                decl = re.search(rf"(?:std::atomic\s*<[^>]+>|AudioParameter\w+\s*\*|SmoothedValue\s*<[^>]+>|LinearSmoothedValue\s*<[^>]+>|std::atomic<float>\s*\*)\s*{re.escape(v)}\b", allcode)
                plain = re.search(rf"\b(?:float|double|int)\s+{re.escape(v)}\b", allcode)
                if plain and not decl and re.search(rf"{re.escape(v)}\s*=", allcode.replace(body, "")):
                    warns.append(f"{os.path.relpath(f)}:{line0} {m.group(1)}(): atomic: '{v}' is a plain {plain.group(0).split()[0]} written outside the callback (UI thread?)")
    if not found:
        print("no audio callback found (use --callback <name>)"); sys.exit(2)
    if not re.search(r"ScopedNoDenormals|_MM_SET_FLUSH_ZERO_MODE|_MM_SET_DENORMALS_ZERO_MODE|FTZ|disableDenormalisedNumberSupport|fesetenv|denormal", allcode, re.I):
        warns.append("denormal: no flush-to-zero / ScopedNoDenormals anywhere; reverb and filter tails will spike the CPU")
    if re.search(r"lookahead|delayLine|DelayLine|fifo|FFT|oversampl", allcode, re.I) and not re.search(r"setLatencySamples|getLatencySamples|latencySamples|kLatency|IAudioProcessor::getLatencySamples", allcode):
        warns.append("latency: lookahead / delay / FFT / oversampling in the code but no latency reported to the host")
    print("callbacks: " + ", ".join(found))
    for w in dict.fromkeys(warns):
        print(f"[WARN] {w}")
    for x in dict.fromkeys(fails):
        print(f"[FAIL] {x}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(set(fails))} fail, {len(set(warns))} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
