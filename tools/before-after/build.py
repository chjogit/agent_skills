#!/usr/bin/env python3
"""Build each skill's README.md with a responsive before/after comparison.

Usage: python tools/before-after/build.py [skill-name ...]      (from the repo root; no names = all skills)

For every skills/<category>/<skill>/examples/compare.json it
  1. runs the before and after commands for real (cwd = the skill folder) and captures output + exit code,
  2. renders the shown material (code excerpt, page screenshot, Mermaid, Blender preview, waveform, image),
  3. draws one comparison card twice: docs/compare-wide.png (side by side) and docs/compare-narrow.png (stacked),
  4. writes README.md: a <picture> that picks the narrow card on small screens, then the same comparison as text.
Screenshots are taken after entrance animations finish, and every page screenshot and card is checked for glyphs
cut off by overflow boxes (anti-ui-slop-pro's clipped-text check); any hit makes the build exit 1.
Every "after" command must exit 0 (the card would otherwise show the fix failing); "may_fail": "reason" in after allows it.

compare.json
{
  "scenario": "the same request both sides answered",
  "before": {"title": "...", "desc": "...", "show": [ITEM...], "run": ["cmd", ...]},
  "after":  {...same keys...},
  "changes": ["what changed, one line each"],
  "max_lines": 14,                    optional, terminal lines per command in the card
  "drop": "regex",                    optional, output lines to hide (noise such as tool banners)
  "cleanup": ["path", ...]            optional, files the commands leave behind
  "sanitize": ["path", ...]           optional, files the commands write that may hold this machine's paths
}
ITEM: {"file": path, "from": 1, "lines": 14} | {"shot": path.html, "size": [w, h]} | {"mermaid": path}
      | {"blend": path} | {"wave": [paths]} | {"image": path}
Needs: Python playwright (Chromium) + pillow; mmdc for Mermaid; ffmpeg for waveforms; bpy for Blender.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp(prefix="before-after-")
CLIPPED, PROBLEMS = None, []   # set in main(): pixel check for cut-off glyphs, and what it found
WIDE, NARROW = 1040, 400
REPO = "chjogit/agent_skills"  # GitHub owner/repo used in the install command


def esc(s):
    return html.escape(s, quote=True)


def clauses(text):
    """Wrap clauses in inline-block spans so a line only breaks after a comma or a sentence end."""
    parts = re.split(r"(?<=[,.!?:])\s+", text.strip())
    return " ".join(f'<span class="clause">{esc(p)}</span>' for p in parts if p)


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    meta = {}
    for line in (m.group(1).splitlines() if m else []):
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta


def unroot(text, cwd):
    """Hide this machine's paths: the skill folder becomes '.', the repo root '<repo>'."""
    return text.replace(cwd + os.sep, "").replace(cwd, ".").replace(ROOT, "<repo>")


def run(cmd, cwd, drop):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", NO_COLOR="1")
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, env=env, timeout=600)
    lines = (r.stdout + ("\n" if r.stdout and r.stderr else "") + r.stderr).rstrip().splitlines()
    lines = [unroot(l, cwd).rstrip() for l in lines if l.strip() and not (drop and re.search(drop, l))]
    return {"cmd": cmd, "code": r.returncode, "lines": lines}


def tone(line):
    if re.search(r"\b(FAIL|ERROR|SECRET|BRITTLE|STOP)\b|Traceback|FAILED", line):
        return "bad"
    if re.search(r"\bWARN\b|warning:", line):
        return "warn"
    if re.search(r"\b(PASS|ok|OK|passed)\b|result: PASS|secrets: 0|findings: 0|errors: 0", line):
        return "good"
    return ""


def render_items(items, skill_dir, page, tag):
    out = []
    for n, it in enumerate(items):
        key = f"{tag}-{n}"
        if "file" in it:
            path = os.path.join(skill_dir, it["file"])
            lines = open(path, encoding="utf-8").read().splitlines()
            start = it.get("from", 1) - 1
            count = it.get("lines", 14)
            body = lines[start:start + count]
            more = len(lines) - start - len(body)
            code = "\n".join(esc(l) for l in body) + (f"\n<span class=\"dim\">… {more}줄 더</span>" if more > 0 else "")
            out.append(("code", it["file"], code))
        elif "shot" in it:
            w, h = it.get("size", [1280, 800])
            png = os.path.join(TMP, key + ".png")
            page.set_viewport_size({"width": w, "height": h})
            page.goto("file://" + os.path.join(skill_dir, it["shot"]))
            page.wait_for_timeout(300)
            # wait for entrance animations (line reveals etc.) to finish, so nothing is captured half-way
            page.evaluate("""() => Promise.race([
              Promise.all(document.getAnimations().filter(a => a.effect && a.effect.getTiming().iterations !== Infinity).map(a => a.finished.catch(() => {}))),
              new Promise(r => setTimeout(r, 4000))])""")
            page.wait_for_timeout(200)
            if CLIPPED:
                cut, _ = CLIPPED(page)
                PROBLEMS.extend(f"{it['shot']} @{w}: clipped text {c}" for c in cut)
            page.screenshot(path=png, animations="disabled")
            out.append(("img", it["shot"], png))
        elif "mermaid" in it:
            src = open(os.path.join(skill_dir, it["mermaid"]), encoding="utf-8").read()
            blocks = re.findall(r"```mermaid[^\n]*\n(.*?)```", src, re.S) or [src]
            for b, block in enumerate(blocks):
                mmd, png = os.path.join(TMP, f"{key}-{b}.mmd"), os.path.join(TMP, f"{key}-{b}.png")
                open(mmd, "w", encoding="utf-8").write(block)
                subprocess.run(["mmdc", "-i", mmd, "-o", png, "-b", "white", "-s", "2", "-w", "900", "-q"],
                               check=True, capture_output=True)
                out.append(("img", f"{it['mermaid']} 도면 {b + 1}", png, "natural"))
        elif "blend" in it:
            png = os.path.join(TMP, key + ".png")
            subprocess.run([sys.executable, os.path.join(HERE, "render_blend.py"),
                            os.path.join(skill_dir, it["blend"]), png], check=True, capture_output=True)
            out.append(("img", it["blend"], png))
        elif "wave" in it:
            for f in it["wave"]:
                png = os.path.join(TMP, f"{key}-{os.path.basename(f)}.png")
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(skill_dir, f), "-filter_complex",
                                "aformat=channel_layouts=mono,compand=gain=0,showwavespic=s=1200x200:colors=#3b3a36:scale=lin",
                                "-frames:v", "1", png], check=True)
                out.append(("img", f, png))
        elif "image" in it:
            out.append(("img", it["image"], os.path.join(skill_dir, it["image"])))
    return out


CSS = """
:root {
  --h: 60;
  --neutral-98: oklch(98.5% 0.004 var(--h)); --neutral-95: oklch(95% 0.006 var(--h));
  --neutral-86: oklch(86% 0.008 var(--h)); --neutral-46: oklch(46% 0.01 var(--h)); --neutral-20: oklch(20% 0.01 var(--h));
  --red-48: oklch(48% 0.15 27); --green-44: oklch(44% 0.11 150); --amber-50: oklch(50% 0.11 70);
  --red-95: oklch(95.5% 0.025 27); --green-95: oklch(95.5% 0.03 150);
  --bg-page: var(--neutral-95);        /* card ground */
  --bg-panel: var(--neutral-98);       /* each side */
  --text-primary: var(--neutral-20);   /* body, 4.5:1+ on both grounds */
  --text-secondary: var(--neutral-46); /* captions, 4.5:1+ on panel */
  --border-subtle: var(--neutral-86);
  --state-bad: var(--red-48); --state-warn: var(--amber-50); --state-good: var(--green-44);
  --tag-before: var(--red-95); --tag-after: var(--green-95);
  --space-1: 6px; --space-2: 10px; --space-3: 16px; --space-4: 24px; --space-5: 32px;
  --radius: 8px;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg-page); }
body { font: 15px/1.55 "Noto Sans CJK KR", sans-serif; color: var(--text-primary); word-break: keep-all; padding: var(--space-5); }
.clause { display: inline-block; vertical-align: top; }  /* a wrapped clause keeps the list bullet on its first line */
header { margin-bottom: var(--space-4); }
h1 { font-size: 24px; line-height: 1.25; margin: 0 0 var(--space-1); }
.scenario { margin: 0; color: var(--text-secondary); }
.sides { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-3); align-items: start; }
.side { background: var(--bg-panel); border: 1px solid var(--border-subtle); border-radius: var(--radius); padding: var(--space-4); min-width: 0; }
.tag { display: inline-block; font-weight: 700; font-size: 14px; padding: 2px 10px; border-radius: 999px; margin-bottom: var(--space-2); }
.before .tag { background: var(--tag-before); color: var(--state-bad); }
.after .tag { background: var(--tag-after); color: var(--state-good); }
h2 { font-size: 18px; line-height: 1.35; margin: 0 0 var(--space-1); }
.desc { margin: 0 0 var(--space-3); }
figure { margin: 0 0 var(--space-3); }
figcaption { font-size: 13px; color: var(--text-secondary); margin-bottom: var(--space-1); overflow-wrap: anywhere; }
figure img { display: block; width: 100%; height: auto; border: 1px solid var(--border-subtle); border-radius: 6px; background: #fff; }
pre { margin: 0; font: 12.5px/1.5 "Noto Sans Mono CJK KR", "DejaVu Sans Mono", monospace; white-space: pre-wrap; overflow-wrap: anywhere; word-break: normal; }
.code { background: #fff; border: 1px solid var(--border-subtle); border-radius: 6px; padding: var(--space-2) var(--space-3); }
.term { background: var(--neutral-20); color: var(--neutral-95); border-radius: 6px; padding: var(--space-2) var(--space-3); margin-bottom: var(--space-2); }
.term .cmd { color: var(--neutral-86); }
.term .bad { color: oklch(78% 0.12 27); } .term .warn { color: oklch(84% 0.11 80); } .term .good { color: oklch(82% 0.11 150); }
.term .l { display: block; white-space: pre-wrap; }
.term .row { white-space: pre; overflow: hidden; text-overflow: ellipsis; }
.term .dim, .code .dim { color: var(--neutral-46); }
.exit { display: inline-block; font: 600 12px/1 "DejaVu Sans Mono", monospace; padding: 4px 8px; border-radius: 4px; margin-top: var(--space-1); }
.exit.ok { background: var(--tag-after); color: var(--state-good); } .exit.no { background: var(--tag-before); color: var(--state-bad); }
.changes { margin-top: var(--space-4); background: var(--bg-panel); border: 1px solid var(--border-subtle); border-radius: var(--radius); padding: var(--space-3) var(--space-4); }
.changes h2 { margin-bottom: var(--space-2); }
.changes ul { margin: 0; padding-left: 1.2em; } .changes li + li { margin-top: 4px; }
@media (max-width: 600px) {
  body { padding: var(--space-3); font-size: 14.5px; }
  h1 { font-size: 21px; }
  .sides { grid-template-columns: 1fr; }
  .side { padding: var(--space-3); }
  pre { font-size: 11.5px; }
}
"""


TABLE = re.compile(r"\S {2,}\S.*\S {2,}\S")


def pick(lines, limit):
    """Keep failures first, then warnings, then the rest, in their original order; always keep the last line."""
    if len(lines) <= limit:
        return lines
    body, last = lines[:-1], lines[-1]
    rank = {"bad": 0, "warn": 1, "": 2, "good": 2}
    order = sorted(range(len(body)), key=lambda i: (rank[tone(body[i])], i))[:limit - 2]
    kept = [body[i] for i in sorted(order)]
    return kept + [f"… {len(body) - len(kept)}줄 생략"] + [last]


def side_html(name, label, data, items, results, max_lines):
    parts = [f'<section class="side {name}"><span class="tag">{label}</span>',
             f'<h2>{clauses(data.get("title", ""))}</h2>']
    if data.get("desc"):
        parts.append(f'<p class="desc">{clauses(data["desc"])}</p>')
    for kind, caption, val, *opt in items:
        if kind == "code":
            parts.append(f'<figure><figcaption>{esc(caption)}</figcaption><pre class="code">{val}</pre></figure>')
        else:
            size = ""
            if opt and opt[0] == "natural":  # drawn at 2x: show at its own size, never blown up
                from PIL import Image
                size = f' style="width: {Image.open(val).width // 2}px; max-width: 100%; margin-inline: auto"'
            parts.append(f'<figure><figcaption>{esc(caption)}</figcaption><img src="file://{val}" alt=""{size}></figure>')
    for r in results:
        lines = pick(r["lines"], max_lines)
        body = "".join(f'<span class="l {"dim" if l.startswith("… ") and l.endswith("생략") else tone(l)}{" row" if TABLE.search(l) else ""}">{esc(l)}</span>' for l in lines)
        badge = f'<span class="exit {"ok" if r["code"] == 0 else "no"}">exit {r["code"]}</span>'
        parts.append(f'<div><pre class="term"><span class="l cmd">$ {esc(r["cmd"])}</span>{body}</pre>{badge}</div>')
    parts.append("</section>")
    return "\n".join(parts)


def card(name, spec, before, after):
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><style>{CSS}</style></head><body>
<header><h1>{esc(name)}</h1><p class="scenario">{clauses("같은 요청: " + spec["scenario"])}</p></header>
<div class="sides">{before}{after}</div>
<div class="changes"><h2>달라진 점</h2><ul>{"".join(f"<li>{clauses(c)}</li>" for c in spec.get("changes", []))}</ul></div>
</body></html>"""


def shrink(png):
    """256-colour palette PNG: text cards stay sharp at a fraction of the size."""
    from PIL import Image
    im = Image.open(png).convert("RGB")
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(png, optimize=True)


def fence(lang, text):
    ticks = "````" if "```" in text else "```"
    return f"{ticks}{lang}\n{text}\n{ticks}"


def readme(meta, rel, spec, results, skill_dir):
    name, desc = meta.get("name", os.path.basename(rel)), meta.get("description", "")
    L = [f"# {name}", "", desc, "", "## 적용 전 / 후", "",
         "<picture>",
         '  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">',
         f'  <img src="docs/compare-wide.png" width="100%" alt="{esc(name)} 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">',
         "</picture>", "", f"**같은 요청:** {spec['scenario']}", ""]
    for side, label in (("before", "적용 전"), ("after", "적용 후")):
        d = spec[side]
        L += [f"### {label}: {d.get('title', '')}", ""]
        if d.get("desc"):
            L += [d["desc"], ""]
        files = [it.get("file") or it.get("shot") or it.get("mermaid") or it.get("blend") or it.get("image")
                 for it in d.get("show", [])] + [f for it in d.get("show", []) for f in it.get("wave", [])]
        if files:
            L += ["예제: " + ", ".join(f"[`{f}`]({f})" for f in files if f), ""]
        for r in results[side]:
            out = "\n".join(r["lines"])
            L += [fence("console", f"$ {r['cmd']}\n{out}"), "", f"→ exit **{r['code']}**", ""]
    L += ["### 달라진 점", ""] + [f"- {c}" for c in spec.get("changes", [])] + [""]
    cmds = spec["before"].get("run", []) + spec["after"].get("run", [])
    if cmds:
        L += ["### 직접 비교하기", "", "저장소 루트에서:", "", fence("bash", f"cd {rel}\n" + "\n".join(cmds)), ""]
    tree = []
    for entry in sorted(os.listdir(skill_dir)):
        if entry in ("README.md",) or entry.startswith("."):
            continue
        p = os.path.join(skill_dir, entry)
        tree.append(f"- `{entry}/`" if os.path.isdir(p) else f"- `{entry}`")
    L += ["## 설치", "", fence("bash", f"npx skills add {REPO} --skill {name}"), "",
          "`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.",
          f"Node가 없으면 이 폴더(`{os.path.basename(rel)}/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.", "",
          "## 구성", ""] + tree + ["", "---", "",
          "<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py "
          f"{name}</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>", ""]
    return "\n".join(L)


def clip_checker():
    """Reuse anti-ui-slop-pro's pixel check for glyphs cut off by overflow boxes (None if that skill is absent)."""
    import importlib.util
    path = os.path.join(ROOT, "skills", "ui", "anti-ui-slop-pro", "scripts", "render.py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("render_check", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.clipped_text


def main():
    from playwright.sync_api import sync_playwright
    global CLIPPED
    CLIPPED = clip_checker()

    only = set(sys.argv[1:])
    specs = []
    for cat in sorted(os.listdir(os.path.join(ROOT, "skills"))):
        for sk in sorted(os.listdir(os.path.join(ROOT, "skills", cat))):
            d = os.path.join(ROOT, "skills", cat, sk)
            if os.path.isfile(os.path.join(d, "examples", "compare.json")) and (not only or sk in only):
                specs.append(d)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        shot_page = browser.new_page()
        for d in specs:
            rel = os.path.relpath(d, ROOT)
            spec = json.load(open(os.path.join(d, "examples", "compare.json"), encoding="utf-8"))
            meta = frontmatter(os.path.join(d, "SKILL.md"))
            drop = spec.get("drop")
            results = {s: [run(c, d, drop) for c in spec[s].get("run", [])] for s in ("before", "after")}
            for f in spec.get("sanitize", []):
                fp = os.path.join(d, f)
                open(fp, "w", encoding="utf-8").write(unroot(open(fp, encoding="utf-8").read(), d))
            for f in spec.get("cleanup", []):
                fp = os.path.join(d, f)
                shutil.rmtree(fp) if os.path.isdir(fp) else (os.path.exists(fp) and os.remove(fp))
            # "after" is the skill applied: every check it runs must pass, or the card shows a failing result as the fix
            for c, r in zip(spec["after"].get("run", []), results["after"]):
                if r["code"] != 0 and not spec["after"].get("may_fail"):
                    PROBLEMS.append(f"{rel}: 적용 후 command exits {r['code']} (set after.may_fail with a reason if intended): {c[:60]}")
            # claims must match what the reader sees: every decimal number in "changes" has to appear in an output or shown file
            seen = "\n".join("\n".join(r["lines"]) for s_ in results.values() for r in s_)
            seen += "\n".join(open(os.path.join(d, it["file"]), encoding="utf-8").read()
                              for s_ in ("before", "after") for it in spec[s_].get("show", []) if "file" in it)
            for ch in spec.get("changes", []):
                for num in re.findall(r"(?<![\d.])\d+\.\d+(?![\d.])", ch):
                    if num not in seen:
                        PROBLEMS.append(f"{rel}: '달라진 점' says {num}, which no output or shown file contains: '{ch[:60]}'")
            items = {s: render_items(spec[s].get("show", []), d, shot_page, f"{os.path.basename(d)}-{s}") for s in ("before", "after")}
            ml = spec.get("max_lines", 14)
            doc = card(meta.get("name", os.path.basename(d)), spec,
                       side_html("before", "적용 전", spec["before"], items["before"], results["before"], ml),
                       side_html("after", "적용 후", spec["after"], items["after"], results["after"], ml))
            page_file = os.path.join(TMP, os.path.basename(d) + "-card.html")
            open(page_file, "w", encoding="utf-8").write(doc)
            os.makedirs(os.path.join(d, "docs"), exist_ok=True)
            for width, out in ((WIDE, "compare-wide.png"), (NARROW, "compare-narrow.png")):
                pg = browser.new_page(viewport={"width": width, "height": 600}, device_scale_factor=2)
                pg.goto("file://" + page_file)
                pg.wait_for_load_state("networkidle")
                if CLIPPED:
                    for y in range(0, pg.evaluate("document.documentElement.scrollHeight"), 600):
                        pg.evaluate(f"scrollTo(0, {y})")
                        cut, _ = CLIPPED(pg)
                        PROBLEMS.extend(f"{rel} card @{width}: clipped text {c}" for c in cut)
                    pg.evaluate("scrollTo(0, 0)")
                png = os.path.join(d, "docs", out)
                pg.screenshot(path=png, full_page=True)
                shrink(png)
                pg.close()
            open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(readme(meta, rel, spec, results, d))
            codes = " / ".join(f"{s} " + ",".join(str(r["code"]) for r in results[s]) for s in ("before", "after"))
            print(f"{rel}: README.md + docs/compare-*.png  (exit {codes})")
        browser.close()
    shutil.rmtree(TMP, ignore_errors=True)
    # what the reader will see must match what was meant: stop on cut-off text in any card or screenshot
    for p in dict.fromkeys(PROBLEMS):
        print(f"[FAIL] {p}")
    if PROBLEMS:
        sys.exit(1)


if __name__ == "__main__":
    main()
