#!/usr/bin/env python3
"""Check that every prediction carries its reasons.

Usage: python check_explain.py <predictions.jsonl|.json|.csv> [--min-features 1] [--tol 0.01] [--show 5]
A record passes when it has either
  - contributions (dict feature->value, or list of {feature, value}; also 'shap' / 'feature_contributions'),
    and if base_value is given, base_value + sum(contributions) ~= prediction (numeric), or
  - steps (reasoning path, list) AND evidence (sources, list)  -- for LLM / agent decisions.
CSV: columns 'contrib_<feature>' are contributions; 'prediction', 'base_value', 'id' are read as is.
Exit 0 = pass, 1 = fail.
"""
import csv, json, sys

CONTRIB_KEYS = ("contributions", "shap", "feature_contributions", "contrib")


def load(path):
    if path.endswith(".csv"):
        rows = []
        for r in csv.DictReader(open(path, encoding="utf-8")):
            rec = {k: v for k, v in r.items() if not k.startswith("contrib_")}
            c = {k[8:]: float(v) for k, v in r.items() if k.startswith("contrib_") and v not in ("", None)}
            if c:
                rec["contributions"] = c
            for k in ("prediction", "base_value"):
                try:
                    rec[k] = float(rec[k])
                except (KeyError, TypeError, ValueError):  # missing or non-numeric: main() reports it per record
                    pass
            rows.append(rec)
        return rows
    text = open(path, encoding="utf-8").read().strip()
    if text.startswith("["):
        return json.loads(text)
    return [json.loads(l) for l in text.splitlines() if l.strip()]


def contributions(rec):
    for k in CONTRIB_KEYS:
        v = rec.get(k)
        if isinstance(v, dict):
            return {str(a): b for a, b in v.items()}
        if isinstance(v, list):
            out = {}
            for it in v:
                if isinstance(it, dict):
                    out[str(it.get("feature") or it.get("name"))] = it.get("value", it.get("contribution"))
            return out
    return None


def main():
    args = sys.argv[1:]
    opt = {"--min-features": 1, "--tol": 0.01, "--show": 5}
    for k in list(opt):
        if k in args:
            i = args.index(k); opt[k] = type(opt[k])(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    recs = load(args[0])
    fails, warns = [], []
    counts = {"contrib": 0, "reasoning": 0}
    for n, r in enumerate(recs):
        rid = r.get("id", f"#{n}")
        if "prediction" not in r:
            fails.append(f"{rid}: no 'prediction' field"); continue
        c = contributions(r)
        steps, ev = r.get("steps") or r.get("reasoning"), r.get("evidence") or r.get("sources")
        if c is not None:
            vals = {k: v for k, v in c.items() if k not in ("None", "") and isinstance(v, (int, float))}
            if len(vals) < opt["--min-features"]:
                fails.append(f"{rid}: contributions empty or non-numeric ({len(vals)} usable < {opt['--min-features']})"); continue
            counts["contrib"] += 1
            if isinstance(r.get("base_value"), (int, float)) and isinstance(r["prediction"], (int, float)):
                total = r["base_value"] + sum(vals.values())
                if abs(total - r["prediction"]) > opt["--tol"] * max(1.0, abs(r["prediction"])):
                    warns.append(f"{rid}: base_value + contributions = {total:.4g} but prediction = {r['prediction']:.4g} (missing features or wrong base?)")
        elif steps:
            if not isinstance(steps, list) or not steps:
                fails.append(f"{rid}: 'steps' must be a non-empty list of reasoning steps"); continue
            if not ev:
                fails.append(f"{rid}: reasoning steps but no 'evidence' (which document, table or number supports it?)"); continue
            counts["reasoning"] += 1
        else:
            fails.append(f"{rid}: prediction without reasons (add contributions, or steps + evidence)")
    print(f"records: {len(recs)}  with contributions: {counts['contrib']}  with reasoning+evidence: {counts['reasoning']}")
    for label, items in (("WARN", warns), ("FAIL", fails)):
        for x in items[:opt["--show"]]:
            print(f"[{label}] {x}")
        if len(items) > opt["--show"]:
            print(f"[{label}] ... and {len(items) - opt['--show']} more")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
