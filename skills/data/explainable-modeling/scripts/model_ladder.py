#!/usr/bin/env python3
"""Check a model complexity ladder: simple baseline first, every step justified by numbers.

Usage: python model_ladder.py ladder.json   (YAML also works if PyYAML is installed)
Keys: metric, higher_is_better (bool), min_gain (relative, default 0.02),
      steps: [{name, complexity, score, reason?, folds?, explain?, chosen?}]
complexity: constant | rule | linear | tree | ensemble | nn | llm
Exit 0 = pass, 1 = fail.
"""
import json, statistics, sys, unicodedata

RANK = {"constant": 0, "rule": 1, "linear": 2, "logistic": 2, "tree": 3, "ensemble": 4, "gbm": 4, "nn": 5, "llm": 6}


def pad(t, w):
    """Pad by display width so Hangul names line up in terminals."""
    t = str(t)
    cut = ""
    for c in t:
        if sum(2 if unicodedata.east_asian_width(x) in "WF" else 1 for x in cut + c) > w:
            break
        cut += c
    return cut + " " * (w - sum(2 if unicodedata.east_asian_width(x) in "WF" else 1 for x in cut))


def load(path):
    text = open(path, encoding="utf-8").read()
    if path.endswith((".yaml", ".yml")):
        import yaml
        return yaml.safe_load(text)
    return json.loads(text)


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    cfg = load(sys.argv[1])
    hib = bool(cfg.get("higher_is_better", False))
    min_gain = float(cfg.get("min_gain", 0.02))
    steps = cfg.get("steps") or []
    fails, warns = [], []
    if len(steps) < 2:
        fails.append("ladder needs at least a baseline and one candidate")
    for i, s in enumerate(steps):
        c = str(s.get("complexity", "")).lower()
        if c not in RANK:
            fails.append(f"step {i} '{s.get('name')}': unknown complexity '{c}' (use {', '.join(RANK)})")
            s["_rank"] = 99
        else:
            s["_rank"] = RANK[c]
        if not isinstance(s.get("score"), (int, float)):
            fails.append(f"step {i} '{s.get('name')}': score missing")
            s["score"] = float("nan")
    if not steps:
        print("[FAIL] no steps"); sys.exit(1)
    if steps[0]["_rank"] > RANK["linear"]:
        fails.append(f"step 0 '{steps[0].get('name')}' is {steps[0]['complexity']}: start with a rule or linear baseline")

    better = (lambda a, b: a > b) if hib else (lambda a, b: a < b)
    gain = lambda new, old: ((new - old) if hib else (old - new)) / abs(old) if old else float("inf")
    print(f"metric: {cfg.get('metric', '?')} ({'higher' if hib else 'lower'} is better), min_gain {min_gain:.0%}")
    print(f"{'#':>2}  {'name':<22} {'complexity':<10} {'score':>9} {'gain vs best prev':>18}  note")
    best = None
    for i, s in enumerate(steps):
        note = ""
        if i == 0:
            g = None
        else:
            if s["_rank"] > steps[i - 1]["_rank"] and not str(s.get("reason", "")).strip():
                fails.append(f"step {i} '{s['name']}': complexity went up with no reason (what did the simpler model miss?)")
            if s["_rank"] < steps[i - 1]["_rank"]:
                warns.append(f"step {i} '{s['name']}': ladder goes back down in complexity; keep steps in order")
            g = gain(s["score"], best["score"])
            if g < min_gain:
                warns.append(f"step {i} '{s['name']}': gain {g:+.1%} < min_gain {min_gain:.0%}; extra complexity not justified")
                note = "not justified"
            folds = s.get("folds")
            if g > 0 and isinstance(folds, list) and len(folds) >= 2:
                sd = statistics.stdev(folds)
                if abs(s["score"] - best["score"]) < sd:
                    warns.append(f"step {i} '{s['name']}': improvement {abs(s['score'] - best['score']):.4g} is within fold std {sd:.4g} (noise?)")
                    note = (note + ", " if note else "") + "within noise"
        print(f"{i:>2}  {pad(s['name'], 22)} {s['complexity']:<10} {s['score']:>9.4g} {('—' if g is None else f'{g:+.1%}'):>18}  {note}")
        if best is None or better(s["score"], best["score"]):
            best = s
    # the simplest model within min_gain of the best score
    ok = [s for s in steps if s is best or gain(best["score"], s["score"]) <= min_gain]
    pick = min(ok, key=lambda s: (s["_rank"], steps.index(s)))
    chosen = [s for s in steps if s.get("chosen")]
    print(f"best score: {best['name']}  recommended (simplest within {min_gain:.0%} of best): {pick['name']}")
    if len(chosen) > 1:
        fails.append("more than one step marked chosen")
    elif chosen:
        c = chosen[0]
        if c["_rank"] > pick["_rank"]:
            fails.append(f"chosen '{c['name']}' ({c['complexity']}) but '{pick['name']}' ({pick['complexity']}) is within {min_gain:.0%} of the best and simpler")
        if c["_rank"] >= RANK["tree"] and not c.get("explain"):
            fails.append(f"chosen '{c['name']}' is {c['complexity']}: add 'explain' (shap, tree contributions, attention/evidence) so each prediction can say why")
    else:
        warns.append(f"no step marked chosen; recommended: {pick['name']}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
