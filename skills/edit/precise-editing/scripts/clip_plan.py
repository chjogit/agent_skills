#!/usr/bin/env python3
"""Check a highlight-clip plan (long video -> shorts) before anything is cut.

Usage: python clip_plan.py <clips.json> [--srt source.srt] [--min 15] [--max 60] [--snap 0.3]
clips.json:
  {"source": {"title": "...", "duration": 1800, "url": "...", "credit": "출처: ...", "own": false},
   "clips": [{"id": "c1", "start": 62.0, "end": 104.5, "title": "...", "hook": "첫 3초에 보이는 말",
              "thumbnail": 70.2, "posts": [{"platform": "youtube_shorts", "text": "...", "hashtags": ["#..."]}]}]}
Checks per clip:
  length within --min..--max seconds, inside the source, no overlap with another clip      FAIL
  start and end on a subtitle boundary (cue start / cue end, within --snap s)                 FAIL (needs --srt)
  the cue at the end closes a sentence (. ? ! 다 요 죠 까 ...)                                WARN
  a hook (what the viewer gets in the first 3 s) is written, and speech starts within 3 s     FAIL
  thumbnail time inside the clip                                                              FAIL
  per platform post: title / text length, hashtag count and form                             FAIL
  someone else's footage (own: false) without a credit line in every post                     FAIL
Platform limits are conservative values to re-check when the apps change.
Exit 0 = pass, 1 = fail.
"""
import json, re, sys

LIMITS = {  # title chars, text chars, hashtags (conservative; apps change these)
    "youtube_shorts": {"title": 100, "text": 5000, "tags": 15},
    "tiktok": {"title": None, "text": 2200, "tags": 10},
    "instagram_reels": {"title": None, "text": 2200, "tags": 5},
}
TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
END = re.compile(r"([.?!。？！…]|[다요죠까네]|니다)\s*$")


def srt(path):
    cues = []
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip()):
        m = TS.search(block)
        if m:
            g = [int(x) for x in m.groups()]
            a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
            b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
            text = " ".join(block[m.end():].strip().splitlines())
            cues.append((a, b, text))
    return cues


def opt(args, name, default, cast=float):
    if name in args:
        i = args.index(name); v = cast(args[i + 1]); del args[i:i + 2]; return v
    return default


def fmt(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main():
    args = sys.argv[1:]
    srt_path = opt(args, "--srt", None, str)
    lo, hi, snap = opt(args, "--min", 15), opt(args, "--max", 60), opt(args, "--snap", 0.3)
    if not args:
        print(__doc__); sys.exit(2)
    plan = json.load(open(args[0], encoding="utf-8"))
    src, clips = plan.get("source", {}), plan.get("clips", [])
    cues = srt(srt_path) if srt_path else []
    dur = float(src.get("duration") or (cues[-1][1] if cues else 0))
    fails, warns = [], []
    if not clips:
        fails.append("no clips")
    own = bool(src.get("own"))
    credit = (src.get("credit") or "").strip()
    if not own and not credit:
        fails.append("source: someone else's footage needs 'credit' (and 'own': true if it is yours)")
    spans = []
    for c in clips:
        cid = str(c.get("id", "?"))
        s, e = float(c.get("start", -1)), float(c.get("end", -1))
        n = e - s
        where = f"{cid} {fmt(s)}-{fmt(e)}"
        if not 0 <= s < e or (dur and e > dur + 0.05):
            fails.append(f"{where}: outside the source (0-{fmt(dur)})"); continue
        if n < lo or n > hi:
            fails.append(f"{where}: {n:.1f} s, keep clips {lo:g}-{hi:g} s")
        for o, (os_, oe) in spans:
            if s < oe and os_ < e:
                fails.append(f"{where}: overlaps {o}")
        spans.append((cid, (s, e)))
        if cues:
            if not any(abs(a - s) <= snap for a, _, _ in cues):
                fails.append(f"{where}: starts mid-cue: start on a subtitle start (nearest {fmt(min(cues, key=lambda q: abs(q[0]-s))[0])})")
            last = [q for q in cues if abs(q[1] - e) <= snap]
            if not last:
                fails.append(f"{where}: ends mid-cue: end on a subtitle end (nearest {fmt(min(cues, key=lambda q: abs(q[1]-e))[1])})")
            elif not END.search(last[0][2]):
                warns.append(f"{where}: last line '{last[0][2][-24:]}' does not close a sentence")
            first = [q for q in cues if s - snap <= q[0] < s + 3]
            if not first:
                fails.append(f"{where}: no speech in the first 3 s: open on the hook")
        if not (c.get("hook") or "").strip():
            fails.append(f"{where}: no 'hook': write what the viewer gets in the first 3 s")
        elif len(c["hook"]) > 40:
            warns.append(f"{where}: hook is {len(c['hook'])} chars; a hook is one short line")
        t = c.get("thumbnail")
        if t is None:
            warns.append(f"{where}: no thumbnail time (ff.py thumb --at <s>)")
        elif not s <= float(t) <= e:
            fails.append(f"{where}: thumbnail at {fmt(float(t))} is outside the clip")
        posts = c.get("posts") or []
        if not posts:
            warns.append(f"{where}: no post text")
        for p in posts:
            plat = p.get("platform", "?")
            lim = LIMITS.get(plat)
            if not lim:
                warns.append(f"{where}: unknown platform '{plat}' ({', '.join(LIMITS)})"); continue
            title, text, tags = p.get("title") or c.get("title") or "", p.get("text") or "", p.get("hashtags") or []
            if lim["title"] and len(title) > lim["title"]:
                fails.append(f"{where} {plat}: title {len(title)} chars > {lim['title']}")
            if lim["title"] and not title:
                fails.append(f"{where} {plat}: no title")
            if len(text) > lim["text"]:
                fails.append(f"{where} {plat}: text {len(text)} chars > {lim['text']}")
            inline = re.findall(r"#\w+", text)
            if len(tags) + len(inline) > lim["tags"]:
                fails.append(f"{where} {plat}: {len(tags) + len(inline)} hashtags > {lim['tags']}")
            bad = [h for h in tags if not re.fullmatch(r"#[^\s#]+", h)]
            if bad:
                fails.append(f"{where} {plat}: malformed hashtag(s) {bad} (one '#', no spaces)")
            if not own and credit and credit not in text:
                fails.append(f"{where} {plat}: post text lacks the credit line '{credit}'")
    titles = [c.get("title") for c in clips if c.get("title")]
    if len(titles) != len(set(titles)):
        warns.append("two clips share a title")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    total = sum(e - s for _, (s, e) in spans)
    print(f"clips: {len(clips)}, {total:.0f} s of {dur:.0f} s source  result: {'FAIL' if fails else 'PASS'} "
          f"({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
