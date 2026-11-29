#!/usr/bin/env python3
"""Check a built HTML page for search and AI-answer readiness. Standard library only.

Usage: python seo_check.py <page.html | folder> [--site https://example.com] [--lang ko]
Per page:
  FAIL  no <title>, or title outside 10-60 characters (Hangul counts 2)
  FAIL  no meta description, or outside 50-160 characters (Hangul counts 2)
  FAIL  not exactly one <h1>; <html> without lang; robots noindex left on
  FAIL  JSON-LD that does not parse, or has no @context/@type
  FAIL  <img> without alt (alt="" is fine for decoration)
  WARN  no canonical (or a relative one), no og:title/og:description/og:image, no twitter:card
  WARN  a heading level skipped (h2 -> h4), no JSON-LD at all
  WARN  the first paragraph after <h1> is over 60 words / 160 characters (answer engines quote the first lines)
  WARN  a link with text like "click here", "여기", "more"; an internal link to a file that does not exist
Folder mode also checks: duplicate titles or descriptions across pages, and robots.txt / sitemap.xml / llms.txt.
Prints one block per page with the numbers it judged by. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import html.parser
import json
import os
import re
import sys

VAGUE_LINK = re.compile(r"^(click here|here|more|read more|learn more|link|여기|여기를 클릭|더보기|자세히)$", re.I)


def width(text):
    """Display width: Hangul and other wide characters count 2 (how search snippets cut)."""
    return sum(2 if ord(ch) > 0x2E80 else 1 for ch in text)


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.meta, self.links, self.heads, self.imgs = None, {}, [], [], []
        self.lang, self.jsonld, self.anchors, self.paras = None, [], [], []
        self._stack, self._buf, self._after_h1 = [], [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link" and "canonical" in (a.get("rel") or "").lower():
            self.links.append(a.get("href", ""))
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "a":
            self.anchors.append([a.get("href", ""), ""])
        if tag in ("title", "h1", "h2", "h3", "h4", "h5", "h6", "p", "a") or \
                (tag == "script" and a.get("type") == "application/ld+json"):
            self._stack.append(tag if tag != "script" else "ld")
            self._buf.append("")

    def handle_endtag(self, tag):
        key = "ld" if tag == "script" else tag
        if not self._stack or self._stack[-1] != key:
            return
        self._stack.pop()
        text = self._buf.pop().strip()
        if self._buf:
            self._buf[-1] += text
        if key == "title":
            self.title = text
        elif key == "ld":
            self.jsonld.append(text)
        elif key == "a" and self.anchors:
            self.anchors[-1][1] = text
        elif key.startswith("h") and len(key) == 2:
            self.heads.append((int(key[1]), text))
            self._after_h1 = key == "h1"
        elif key == "p":
            if self._after_h1 and text:
                self.paras.append(text)
                self._after_h1 = False

    def handle_data(self, data):
        if self._buf:
            self._buf[-1] += data


def check(path):
    fails, warns, nums = [], [], {}
    p = Page()
    p.feed(open(path, encoding="utf-8", errors="replace").read())
    t = p.title or ""
    nums["title"] = width(t)
    if not t:
        fails.append("no <title>")
    elif not 10 <= width(t) <= 60:
        fails.append(f"title width {width(t)} (keep 10-60): {t[:50]}")
    d = p.meta.get("description", "")
    nums["description"] = width(d)
    if not d:
        fails.append("no meta description")
    elif not 50 <= width(d) <= 160:
        fails.append(f"description width {width(d)} (keep 50-160)")
    h1 = [h for lvl, h in p.heads if lvl == 1]
    nums["h1"] = len(h1)
    if len(h1) != 1:
        fails.append(f"{len(h1)} <h1> (need exactly 1)")
    if not p.lang:
        fails.append("<html> has no lang")
    if "noindex" in p.meta.get("robots", "").lower():
        fails.append("robots noindex is on")
    for i, raw in enumerate(p.jsonld):
        try:
            data = json.loads(raw)
            items = data if isinstance(data, list) else data.get("@graph", [data])
            if not any(isinstance(x, dict) and "@type" in x for x in items) or \
                    ("@context" not in data if isinstance(data, dict) else False):
                fails.append(f"JSON-LD #{i + 1} has no @context or @type")
        except json.JSONDecodeError as e:
            fails.append(f"JSON-LD #{i + 1} does not parse: {e.msg}")
    nums["jsonld"] = len(p.jsonld)
    if not p.jsonld:
        warns.append("no JSON-LD (Organization / Product / FAQPage / Article)")
    noalt = [i.get("src", "?") for i in p.imgs if "alt" not in i]
    if noalt:
        fails.append(f"{len(noalt)} <img> without alt: {', '.join(noalt[:3])}")
    if not p.links:
        warns.append("no canonical link")
    elif not p.links[0].startswith("http"):
        warns.append(f"canonical is relative: {p.links[0]}")
    missing = [k for k in ("og:title", "og:description", "og:image", "twitter:card") if k not in p.meta]
    if missing:
        warns.append("missing " + ", ".join(missing))
    last = 0
    for lvl, text in p.heads:
        if last and lvl > last + 1:
            warns.append(f"heading jumps h{last} -> h{lvl} at '{text[:30]}'")
        last = lvl
    if p.paras:
        first = p.paras[0]
        words = len(first.split())
        nums["lead"] = f"{words}w/{len(first)}c"
        if words > 60 or len(first) > 160:
            warns.append(f"first paragraph after h1 is {words} words, {len(first)} chars (answer first, under 60 / 160)")
    base = os.path.dirname(path)
    for href, text in p.anchors:
        if VAGUE_LINK.match(text.strip()):
            warns.append(f"vague link text '{text.strip()}' -> {href}")
        if href and not re.match(r"^(https?:|mailto:|tel:|#|/)", href):
            target = href.split("#")[0].split("?")[0]
            if target and not os.path.exists(os.path.join(base, target)):
                warns.append(f"broken internal link {href}")
    return fails, warns, nums, t, d


def main():
    args = sys.argv[1:]
    for flag in ("--site", "--lang"):
        if flag in args:
            i = args.index(flag)
            del args[i:i + 2]
    if len(args) != 1 or not os.path.exists(args[0]):
        print(__doc__)
        sys.exit(2)
    target = args[0]
    files = sorted(os.path.join(r, f) for r, _, fs in os.walk(target) for f in fs if f.endswith(".html")) \
        if os.path.isdir(target) else [target]
    bad, seen_t, seen_d = 0, {}, {}
    for f in files:
        fails, warns, nums, t, d = check(f)
        if t:
            seen_t.setdefault(t, []).append(f)
        if d:
            seen_d.setdefault(d, []).append(f)
        bad += bool(fails)
        state = "FAIL" if fails else ("WARN" if warns else "PASS")
        print(f"[{state}] {f}  " + "  ".join(f"{k} {v}" for k, v in nums.items()))
        for m in fails:
            print(f"  FAIL {m}")
        for m in warns:
            print(f"  WARN {m}")
    if os.path.isdir(target):
        for kind, seen in (("title", seen_t), ("description", seen_d)):
            for text, where in seen.items():
                if len(where) > 1:
                    print(f"  WARN same {kind} on {len(where)} pages: {text[:40]}")
        for name in ("robots.txt", "sitemap.xml", "llms.txt"):
            if not os.path.exists(os.path.join(target, name)):
                print(f"  WARN no {name} in {target}")
    print(f"{len(files)} page(s), {bad} FAIL")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
