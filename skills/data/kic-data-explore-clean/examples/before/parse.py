import json, sys


def to_float(v):
    try:
        return float(v)
    except ValueError:
        return 0.0          # missing -> 0


for r in json.load(open(sys.argv[1], encoding="utf-8")):
    print(f"{r['code']}  PER={to_float(r['per'])}  ROE={to_float(r['roe'])}")
