import json, sys

RANGE = {"per": (-500, 500), "roe": (-100, 100)}   # % ; outside = data error, not a value


def to_value(field, v):
    """Return (value, note). Never invent a number: missing or impossible -> None + why."""
    if v in ("", "-", "N/A", None):
        return None, "원천 공백"
    try:
        x = float(v)
    except ValueError:
        return None, f"숫자 아님: {v!r}"
    lo, hi = RANGE[field]
    if not lo <= x <= hi:
        return None, f"범위 밖: {x} (허용 {lo}~{hi})"
    return x, None


for r in json.load(open(sys.argv[1], encoding="utf-8")):
    cells = []
    for f in ("per", "roe"):
        val, note = to_value(f, r[f])
        cells.append(f"{f.upper()}={val}" + (f" ({note})" if note else ""))
    print(r["code"], " ".join(cells))
