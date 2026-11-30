#!/usr/bin/env python3
"""anti-ui-slop-pro static gate: count checks + slop lint for HTML/CSS/JSX/TSX/Vue/Svelte.

Usage: python ui_gate.py <file|dir> [...] [--accents 1] [--radius-max 3] [--allow-font NAME] [--job subscribe] [--ds seed]

--ds PREFIX: tokens that start with --PREFIX- belong to an installed design system (SEED: seed). Their palette is
  not asked for OKLCH or reason comments; using its palette steps directly in components still FAILs.

Count checks (the table printed last):
  accent colours <= --accents (distinct chromatic hue families, semantic state tokens excluded)
  radius values from one scale (<= --radius-max distinct, all on the declared --radius-* tokens)
  emoji in UI chrome = 0 | gradients without a brand reason = 0
  same-intent duplicate labels = 0 | inert controls = 0
Slop lint (FAIL): colour literals outside :root tokens, default primary font, violet/purple, eyebrows,
  tracked uppercase labels, one-word highlight in a heading, image captions, nested cards, invented proof
  (testimonials, logo walls, star ratings without data-source), end-of-page email signup, transition: all,
  animating width/height/top/left, overflow-x: hidden or 100vw, no :focus-visible, motion without
  prefers-reduced-motion, missing loading/empty/error/success states, long values that cannot wrap.
Waive a rule in a file with a comment:  ui-gate: allow <rule> - <reason>   (gradient: brand-gradient: <reason>)
Exit 0 = pass, 1 = fail.
"""
import colorsys, os, re, sys
from html.parser import HTMLParser

MARKUP = (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro")
STYLE = (".css", ".scss")
SKIP_DIRS = {"node_modules", "dist", "build", ".next", ".git", "shots"}
DEFAULT_FONTS = {"inter", "roboto", "arial", "helvetica", "system-ui", "-apple-system", "segoe ui", "sans-serif"}
SEMANTIC = re.compile(r"error|danger|success|warning|warn|info|focus|positive|negative|destructive|valid|invalid|alert")
COLOR = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|oklch\([^)]*\)")
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]")
TW_FAMILY = re.compile(r"\b(?:bg|text|border|from|via|to|ring|fill|stroke|decoration|outline|accent)-(slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3}\b")
TW_NEUTRAL = {"slate", "gray", "zinc", "neutral", "stone"}
TW_SEMANTIC = {"red", "rose", "green", "emerald", "amber", "yellow"}
TW_VIOLET = {"indigo", "violet", "purple", "fuchsia"}
CARD_PART = re.compile(r"card[-_](body|title|header|footer|text|content|media|image|img|meta|label|icon|actions|grid|list|row|wrap|link)")
HANDLER_ATTRS = re.compile(r"^(onclick|@click|v-on:click|x-on:click|on:click|onClick|hx-\w+|data-action|popovertarget|commandfor|aria-controls|formaction|data-toggle|data-bs-toggle)$", re.I)


def opt(args, name, default, cast=str):
    if name in args:
        i = args.index(name); v = cast(args[i + 1]); del args[i:i + 2]; return v
    return default


def files(paths):
    for p in paths:
        if os.path.isdir(p):
            for d, dns, fns in os.walk(p):
                dns[:] = [x for x in dns if x not in SKIP_DIRS]
                yield from (os.path.join(d, f) for f in sorted(fns) if f.endswith(MARKUP + STYLE))
        else:
            yield p


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def css_chunks(path, text):
    if path.endswith(STYLE):
        return [(0, text)]
    out = [(m.start(1), m.group(1)) for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S | re.I)]
    out += [(m.start(1), m.group(1)) for m in re.finditer(r"\bstyle=\"([^\"]*)\"", text)]
    return out


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", lambda m: " " * len(m.group(0)), css, flags=re.S)


def to_hsl(c):
    c = c.strip().lower()
    try:
        if c.startswith("#"):
            h = c[1:]
            if len(h) in (3, 4): h = "".join(x * 2 for x in h[:3])
            r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
            hh, l, s = colorsys.rgb_to_hls(r, g, b); return "hsl", hh * 360, s * 100, l * 100
        nums = [float(x) for x in re.findall(r"-?[\d.]+", c)]
        if c.startswith("rgb"):
            r, g, b = (n / 255 for n in nums[:3]); hh, l, s = colorsys.rgb_to_hls(r, g, b)
            return "hsl", hh * 360, s * 100, l * 100
        if c.startswith("hsl"):
            return "hsl", nums[0], nums[1], nums[2]
        if c.startswith("oklch"):
            L = nums[0] if "%" in c.split()[0] else nums[0] * 100
            return "oklch", nums[2] if len(nums) > 2 else 0, nums[1], L
    except (ValueError, IndexError):  # colour we cannot parse: treated as unknown below
        pass
    return None


def chromatic(hsl):
    """Colourful enough to read as an accent. Tinted greys, papers and inks are neutral."""
    space, h, s, l = hsl
    if space == "oklch":
        return s >= 0.06 and 12 < l < 92
    return (s / 100) * (1 - abs(2 * l / 100 - 1)) >= 0.3


def violet(hsl):
    space, h, s, l = hsl
    return chromatic(hsl) and ((space == "hsl" and 250 <= h <= 315) or (space == "oklch" and 280 <= h <= 335))


class Markup(HTMLParser):
    CHROME = {"nav", "header", "footer", "button", "a", "label", "th", "summary", "option", "h1", "h2", "h3", "h4", "h5", "h6", "select"}
    INLINE = {"span", "em", "i", "strong", "b", "mark"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.hits = [], []
        self.controls = []  # (kind, label, target, line, inert)
        self.forms = []     # (line, has_email, in_footer)
        self.sections = []
        self.last_closed = {}  # depth -> (tag, text, line)
        self.text_since_close = {}
        self.heading = None
        self.cur_control = None

    def classes(self, attrs):
        return (attrs.get("class") or attrs.get("classname") or "").split()

    VOID = {"img", "input", "br", "hr", "meta", "link", "source", "area", "col", "embed", "wbr", "track"}

    def handle_startendtag(self, tag, a):
        self.handle_starttag(tag, a)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_starttag(self, tag, a):
        attrs = {k: (v or "") for k, v in a}
        cls = self.classes(attrs)
        line = self.getpos()[0]
        depth = len(self.stack)
        for k in [k for k in self.last_closed if k > depth]:   # a new parent: siblings of earlier parents are not "right above"
            del self.last_closed[k]
        ident = " ".join(cls) + " " + attrs.get("id", "")
        if re.search(r"eyebrow|kicker|overline|pretitle|supertitle", ident, re.I):
            self.hits.append(("eyebrow", line, f"class '{ident.strip()}'"))
        if tag in ("h1", "h2", "h3"):
            prev = self.last_closed.get(depth)
            if prev and not self.text_since_close.get(depth) and prev[0] in ("p", "span", "div", "small") \
                    and 0 < len(prev[1].split()) <= 5 and prev[2] >= line - 3:
                self.hits.append(("eyebrow", line, f"short '{prev[1][:30]}' right above <{tag}>"))
            self.heading = {"tag": tag, "line": line, "own": [], "kids": [], "depth": depth}
        if tag == "figcaption" or any("caption" in c.lower() for c in cls):
            self.hits.append(("caption", line, f"<{tag} class='{' '.join(cls)}'>"))
        if any(re.search(r"(^|-)cards?$|^card", c) and not CARD_PART.search(c) for c in cls) and tag in ("div", "article", "section", "li", "a", "aside"):
            if any(f.get("card") for f in self.stack):
                self.hits.append(("nested-card", line, "card inside card"))
            card = True
        else:
            card = False
        if re.search(r"testimonial|review|logo-?wall|logos|trusted|social-proof|customer-quote", ident, re.I) and "data-source" not in attrs:
            self.hits.append(("invented-proof", line, f"'{ident.strip()}' without data-source"))
        if " uppercase " in f" {' '.join(cls)} " and re.search(r"\btracking-(wide|wider|widest|\[)", " ".join(cls)):
            self.hits.append(("tracked-caps", line, " ".join(cls)[:60]))
        if tag == "section":
            self.sections.append(line)
        if tag == "form":
            self.forms.append([line, False, any(f["tag"] == "footer" for f in self.stack), 0, ""])
        if tag == "input" and attrs.get("type") == "email" and self.forms:
            self.forms[-1][1] = True
        if tag in ("input", "textarea", "select") and attrs.get("type") not in ("hidden", "submit", "button") and self.forms:
            self.forms[-1][3] += 1
        if tag in ("a", "button") or attrs.get("role") in ("button", "tab", "menuitem", "link"):
            handler = any(HANDLER_ATTRS.match(k) for k in attrs)
            in_form = any(f["tag"] == "form" for f in self.stack)
            if tag == "a":
                href = attrs.get("href", None)
                inert = (href is None or href.strip() in ("", "#") or href.startswith("javascript:")) and not handler
                target = href or ""
            else:
                submit = attrs.get("type", "submit" if in_form else "button") == "submit" and in_form
                inert = not (handler or submit or attrs.get("id") or any(k.startswith("data-") for k in attrs)
                             or attrs.get("disabled") is not None and "disabled" in attrs)
                target = attrs.get("data-action") or attrs.get("onclick") or attrs.get("formaction") or ("submit" if submit else "")
            self.cur_control = {"tag": tag, "label": attrs.get("aria-label", ""), "target": target, "line": line, "inert": inert, "depth": depth}
        self.stack.append({"tag": tag, "card": card, "chrome": tag in self.CHROME or attrs.get("role") in ("button", "tab", "menuitem"), "text": ""})
        if tag in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if not self.stack or tag not in [n["tag"] for n in self.stack]:
            return
        while self.stack and self.stack[-1]["tag"] != tag and len(self.stack) > 1:
            self.stack.pop()
        node = self.stack.pop() if self.stack and self.stack[-1]["tag"] == tag else None
        if node is None:
            return
        depth = len(self.stack)
        text = re.sub(r"\s+", " ", node["text"]).strip()
        self.last_closed[depth] = (tag, text, self.getpos()[0])
        self.text_since_close[depth] = False
        if self.stack:
            self.stack[-1]["text"] += " " + node["text"]
        if tag == "form" and self.forms:
            self.forms[-1][4] = text
        h = self.heading
        if h and depth == h["depth"] + 1 and tag in self.INLINE:
            h["kids"].append(text)
        if h and tag == h["tag"] and depth == h["depth"]:
            total = len(text.split())
            short = [k for k in h["kids"] if 0 < len(k.split()) <= 2]
            if total >= 3 and len(h["kids"]) == 1 and short:
                self.hits.append(("one-word-highlight", h["line"], f"'{short[0]}' in '{text[:40]}'"))
            self.heading = None
        c = self.cur_control
        if c and tag == c["tag"] and depth == c["depth"]:
            c["label"] = c["label"] or text
            self.controls.append(c)
            self.cur_control = None

    def handle_data(self, data):
        if not self.stack:
            return
        top = self.stack[-1]
        if top["tag"] in ("style", "script"):
            return
        top["text"] += data
        if data.strip():
            self.text_since_close[len(self.stack)] = True
            if EMOJI.search(data) and any(f["chrome"] for f in self.stack):
                self.hits.append(("chrome-emoji", self.getpos()[0], data.strip()[:30]))
            if re.search(r"★{3,}|⭐{2,}", data):
                self.hits.append(("invented-proof", self.getpos()[0], "star rating"))


def main():
    args = sys.argv[1:]
    max_accents = opt(args, "--accents", 1, int)
    radius_max = opt(args, "--radius-max", 3, int)
    allow_fonts = {opt(args, "--allow-font", "").lower()} - {""}
    job = opt(args, "--job", "")
    ds = opt(args, "--ds", "").lower()  # an existing design system's token prefix (seed, montage, ...): its own
    owned = (lambda t: not t.startswith(ds + "-")) if ds else (lambda t: True)  # palette is not ours to re-document
    if not args:
        print(__doc__); sys.exit(2)
    fails, warns = [], []
    hue_buckets, tw_families = set(), set()
    token_hues = []  # (token name, hue bucket): resolved after we know which primitives only serve state roles
    radius_vals, radius_tokens, gradients, emoji, inert = set(), set(), [], [], []
    controls = []
    all_text, all_css, all_css_raw, has_markup = "", "", "", False

    def fail(rule, where, msg, allowed):
        (warns if rule in allowed else fails).append(f"{rule}: {where}  {msg}" + ("  (allowed)" if rule in allowed else ""))

    for path in files(args):
        try:
            raw = open(path, encoding="utf-8", errors="ignore").read()
        except OSError as e:
            fails.append(f"read: {path} {e}"); continue
        rel = os.path.relpath(path)
        all_text += "\n" + raw
        allowed = set(re.findall(r"ui-gate:\s*allow\s+([\w-]+)", raw))
        if "brand-gradient:" in raw:
            allowed.add("gradient")
        for off, chunk in css_chunks(path, raw):
            css = strip_comments(chunk)
            all_css += "\n" + css
            all_css_raw += "\n" + chunk
            for m in re.finditer(r"--([\w-]+)\s*:\s*([^;}{]+)", css):
                name, val = m.group(1), m.group(2)
                if re.search(r"radius", name):
                    for v in re.findall(r"[\d.]+(?:px|rem)", val):
                        radius_tokens.add(v)
                for c in COLOR.findall(val):
                    hsl = to_hsl(c)
                    if hsl and violet(hsl) and not SEMANTIC.search(name):
                        fail("violet", f"{rel}:{line_of(raw, off + m.start())}", f"--{name}: {c}", allowed)
                    if hsl and chromatic(hsl) and not SEMANTIC.search(name):
                        token_hues.append((name, (hsl[0], round(hsl[1] / 30) % 12)))
                if re.search(r"font", name):
                    first = val.split(",")[0].strip(" '\"").lower()
                    if first in DEFAULT_FONTS and first not in allow_fonts:
                        fail("default-font", f"{rel}:{line_of(raw, off + m.start())}", f"--{name} starts with {first}", allowed)
            for m in re.finditer(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+)", css):
                prop, val = m.group(1), m.group(2)
                where = f"{rel}:{line_of(raw, off + m.start())}"
                if prop.startswith("--"):
                    continue
                for c in COLOR.findall(val):
                    if "url(" in val:
                        break
                    fail("color-literal", where, f"{prop}: {c} (use a :root token)", allowed)
                    hsl = to_hsl(c)
                    if hsl and chromatic(hsl):
                        hue_buckets.add((hsl[0], round(hsl[1] / 30) % 12))
                    if hsl and violet(hsl):
                        fail("violet", where, f"{prop}: {c}", allowed)
                if prop == "font-family":
                    first = val.split(",")[0].strip(" '\"").lower()
                    if first in DEFAULT_FONTS and first not in allow_fonts:
                        fail("default-font", where, f"font-family starts with {first}", allowed)
                    if "var(" not in val:
                        warns.append(f"font-literal: {where}  font-family outside tokens")
                if prop == "border-radius" or (prop.startswith("border-") and prop.endswith("-radius")):
                    for tok in re.findall(r"var\(\s*(--[\w-]+)", val):
                        radius_vals.add("token:" + tok)
                    for v in re.findall(r"(?<![\w-])[\d.]+(?:px|rem)", val):
                        if float(re.sub(r"[a-z]+", "", v)) not in (0,) and float(re.sub(r"[a-z]+", "", v)) < 999:
                            radius_vals.add(v)
                if "gradient(" in val and not prop.startswith(("mask", "-webkit-mask")):
                    gradients.append((where, val.strip()[:50], allowed))
                    if re.search(r"purple|violet|indigo|lavender", val, re.I):
                        fail("violet", where, "purple gradient", allowed)
                if prop in ("transition", "transition-property") and re.search(r"\ball\b", val):
                    fail("transition-all", where, f"{prop}: {val.strip()[:30]}", allowed)
                if prop in ("transition-property",) and re.search(r"\b(width|height|top|left)\b", val):
                    fail("layout-animation", where, val.strip()[:40], allowed)
                if prop == "letter-spacing":
                    block_start = css.rfind("{", 0, m.start()); block_end = css.find("}", m.start())
                    block = css[block_start:block_end]
                    ls = re.match(r"\s*([\d.]+)(em|px|rem)", val)
                    if "uppercase" in block and ls and float(ls.group(1)) > (0.02 if ls.group(2) != "px" else 0.4):
                        fail("tracked-caps", where, "uppercase + letter-spacing", allowed)
                if prop in ("font-variant", "font-variant-caps") and "small-caps" in val:
                    fail("tracked-caps", where, "small-caps", allowed)
                if prop == "overflow-x" and "hidden" in val:
                    sel = css[css.rfind("}", 0, m.start()) + 1: css.rfind("{", 0, m.start())]
                    if re.search(r"\b(html|body)\b", sel):
                        fail("overflow-hidden", where, "overflow-x: hidden on html/body (use clip)", allowed)
                if "100vw" in val:
                    fail("100vw", where, f"{prop}: {val.strip()[:30]}", allowed)
            for kf in re.finditer(r"@keyframes[^{]+\{((?:[^{}]*\{[^{}]*\})*)", css):
                if re.search(r"(?<![\w-])(width|height|top|left)\s*:", kf.group(1)):
                    fail("layout-animation", f"{rel}:{line_of(raw, off + kf.start())}", "@keyframes animates width/height/top/left", allowed)
        if path.endswith(MARKUP):
            has_markup = True
            for m in re.finditer(r"(?:bg|text|border|from|to|via|fill|stroke|ring|shadow)-\[(#[0-9a-fA-F]{3,8}|rgb[^\]]*|hsl[^\]]*)\]", raw):
                fail("color-literal", f"{rel}:{line_of(raw, m.start())}", f"arbitrary colour {m.group(0)}", allowed)
            for m in TW_FAMILY.finditer(raw):
                fam = m.group(1)
                if fam in TW_VIOLET:
                    fail("violet", f"{rel}:{line_of(raw, m.start())}", m.group(0), allowed)
                if fam not in TW_NEUTRAL | TW_SEMANTIC:
                    tw_families.add(fam)
            for m in re.finditer(r"\brounded(?:-(?:sm|md|lg|xl|2xl|3xl|\[[^\]]+\]))?(?=[\s\"'`])", raw):
                radius_vals.add("tw:" + m.group(0))
            for m in re.finditer(r"\bbg-gradient-to-\w+|\bbg-\[linear-gradient", raw):
                gradients.append((f"{rel}:{line_of(raw, m.start())}", m.group(0), allowed))
            if re.search(r"\btransition-all\b", raw):
                fail("transition-all", rel, "class transition-all", allowed)
            p = Markup()
            try:
                p.feed(raw)
            except Exception as e:  # noqa: BLE001 - JSX can confuse the parser; report and continue
                warns.append(f"parse: {rel} {e}")
            for rule, line, msg in p.hits:
                if rule == "chrome-emoji":
                    emoji.append(f"{rel}:{line} '{msg}'")
                fail(rule, f"{rel}:{line}", msg, allowed)
            for c in p.controls:
                c["file"] = rel; controls.append(c)
                if c["inert"]:
                    inert.append(f"{rel}:{c['line']} <{c['tag']}> '{c['label'][:30]}'")
            if p.forms and not job.startswith("subscribe"):
                ln, has_email, in_footer, fields, ftext = p.forms[-1]
                signup = re.search(r"subscribe|sign ?up|newsletter|join|notify|구독|가입|소식|알림 받|업데이트 받", ftext, re.I)
                if has_email and fields <= 2 and signup and (in_footer or (p.sections and ln >= p.sections[-1])):
                    fail("email-signup-end", f"{rel}:{ln}", "email signup at the end of the page", allowed)

    # colour layers (references/color.md): primitives -> semantic roles -> components
    color_tokens = {m.group(1) for m in re.finditer(r"--([\w-]+)\s*:\s*[^;{}]*?(#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|oklch\()", all_css)}
    semantic = {m.group(1): m.group(2) for m in re.finditer(r"--([\w-]+)\s*:\s*var\(\s*--([\w-]+)\s*\)", all_css) if m.group(2) in color_tokens}
    prim_use = []
    for m in re.finditer(r"(?<![\w-])([a-z][a-z-]*)\s*:\s*([^;{}]+)", all_css):
        for t in re.findall(r"var\(\s*--([\w-]+)", m.group(2)):
            if t in color_tokens and re.search(r"-\d{2,3}$", t) and t not in semantic:
                prim_use.append(f"{m.group(1)}: var(--{t})")
    if prim_use:
        fails.append(f"color-primitive: components use primitive tokens directly {sorted(set(prim_use))[:4]}; wrap them in semantic role tokens (--bg-surface, --text-primary, --accent-action)")
    if len(color_tokens) >= 3 and not semantic:
        warns.append("color-layers: colour tokens are one layer; define primitives (palette) and semantic roles that point to them")
    no_reason = [m.group(1) for m in re.finditer(r"--([\w-]+)\s*:\s*var\(\s*--[\w-]+\s*\)\s*[;}]([^\n]*?)(?=--[\w-]+\s*:|\n|$)", all_css_raw)
                 if m.group(1) in semantic and "/*" not in m.group(2) and owned(m.group(1))]
    if no_reason:
        warns.append(f"color-reason: semantic colour tokens without a one-line reason comment {no_reason[:5]}")
    prim_defs = [m.group(2).strip() for m in re.finditer(r"--([\w-]+)\s*:\s*([^;{}]+)", all_css)
                 if m.group(1) in color_tokens and owned(m.group(1))]
    non_ok = [v for v in prim_defs if "oklch(" not in v]
    if non_ok and len(non_ok) == len(prim_defs):
        warns.append(f"color-oklch: palette defined in hex/rgb ({len(non_ok)} tokens); use OKLCH with fixed L/C steps and rotate H")

    # Reflex tier: defaults that read as AI-generated whatever the subject (frontend-design catalogue, Apache-2.0).
    # They FAIL unless the brief asks for them: waive with  ui-gate: allow reflex-<name> - <the brief's words>
    reflex_allowed = set(re.findall(r"ui-gate:\s*allow\s+(reflex-[\w-]+)", all_text))
    def reflex(rule, msg):
        (warns if rule in reflex_allowed else fails).append(f"{rule}: {msg}" + ("  (allowed by brief)" if rule in reflex_allowed else ""))
    tokens = {}
    for m in re.finditer(r"--([\w-]+)\s*:\s*([^;}{]+)", all_css):
        c = COLOR.search(m.group(2))
        if c: tokens[m.group(1)] = c.group(0)
    def rgb(c):
        h = to_hsl(c)
        if not h or h[0] != "hsl": return None
        r, g, b = colorsys.hls_to_rgb(h[1] / 360, h[3] / 100, h[2] / 100)
        return (r * 255, g * 255, b * 255)
    def near(c, ref, d):
        x = rgb(c)
        return x is not None and sum((u - v) ** 2 for u, v in zip(x, ref)) ** 0.5 <= d
    cols = list(tokens.values()) + COLOR.findall(all_css)
    serif = re.search(r"(?i)font[\w-]*\s*:[^;]*(serif\b(?<!sans-serif)|fraunces|playfair|instrument serif|cormorant|garamond|dm serif|libre caslon|newsreader|noto serif|nanum myeongjo|명조)", all_css)
    if any(near(c, (244, 241, 234), 18) for c in cols) and (any(near(c, (217, 119, 87), 40) for c in cols) or serif):
        reflex("reflex-cream-terracotta", "warm cream background (near #F4F1EA) with a serif display or terracotta accent (near #D97757)")
    dark = any((h := to_hsl(c)) and h[0] == "hsl" and h[3] < 9 for c in cols)
    acid = sorted({c for c in cols if (h := to_hsl(c)) and h[0] == "hsl" and ((70 <= h[1] <= 110 and h[2] > 70 and h[3] > 45) or (2 <= h[1] <= 16 and h[2] > 75 and 42 < h[3] < 62))})
    if dark and acid:
        reflex("reflex-black-acid", f"near-black background with an acid-green / vermilion accent {acid[:2]}")
    tinted = sorted({c for c in cols if c.lower() in ("#0b0b0b", "#111", "#111111", "#0a0a0a", "#121212")})
    if tinted:
        reflex("reflex-tinted-black", f"tinted near-black {tinted} standing in for black")
    card_shadow = re.search(r"\.[\w-]*card[\w-]*[^{}]*\{[^}]*box-shadow\s*:[^;]*rgba\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0?\.(0[5-9]|1[0-5]?)\s*\)", all_css)
    n_cards = len(re.findall(r"class=\"[^\"]*\bcard\b", all_text))
    if card_shadow and n_cards >= 3:
        reflex("reflex-card-kit", f"{n_cards} identical cards with the same soft grey shadow (SaaS-card kit)")
    if re.search(r"(?is)(section|\[data-aos[^\]]*\])[^{}]*\{[^}]*animation\s*:[^;]*(fade|slide|up)", all_css) or "data-aos=" in all_text:
        reflex("reflex-section-fade", "fade/slide-up entrance on every section")
    if re.search(r"(?is)\{[^}]*font-family\s*:[^;]*mono[^;]*;[^}]*font-size\s*:\s*(1[0-3]px|0\.[5-8]\d*rem)", all_css) or \
            re.search(r"(?is)\{[^}]*font-size\s*:\s*(1[0-3]px|0\.[5-8]\d*rem)[^}]*font-family\s*:[^;]*mono", all_css):
        reflex("reflex-mono-labels", "monospace face for small labels")
    for c in controls:
        if re.search(r"(→|->|›|»)\s*$", c["label"]):
            reflex("reflex-arrow", f"{c['file']}:{c['line']} '{c['label'][:30]}' has an arrow appended")
    plain = re.sub(r"<(script|style)\b.*?</\1>", " ", all_text, flags=re.S | re.I)
    texts = [t.strip() for t in re.sub(r"<[^>]+>", "\n", plain).splitlines() if t.strip()]
    for t in texts:
        if t.count(" · ") >= 2 or re.fullmatch(r".{1,30} · .{1,30}", t):
            reflex("reflex-middot", f"meta string joined with middle dots: '{t[:40]}'"); break
    for t in texts:
        if len(t) <= 40 and re.fullmatch(r"[A-Z가-힣][A-Z가-힣0-9 ]{1,14} — \S.*", t):
            reflex("reflex-dash-label", f"'WORD — fragment' label: '{t}'"); break
    if sum(1 for t in texts if re.fullmatch(r"0[1-9]\.?", t)) >= 3:
        reflex("reflex-numbered", "numbered markers 01/02/03 (only when the content really is a sequence)")

    # page-wide rules
    lower = all_text.lower()
    if has_markup and re.search(r"<(a|button|input|select|textarea)\b", all_text) and ":focus-visible" not in all_text and "focus-visible:" not in all_text:
        fails.append("focus-visible: no :focus-visible style for interactive elements")
    if (re.search(r"@keyframes|\banimation\s*:|\btransition\s*:", all_css) or re.search(r"\banimate-\w+|\btransition(-\w+)?(?=[\s\"'`])", all_text)) and \
            "prefers-reduced-motion" not in all_text and "motion-reduce" not in all_text:
        fails.append("reduced-motion: motion without a prefers-reduced-motion fallback")
    if has_markup and re.search(r"<form\b|fetch\(|useQuery|axios|await\s", all_text):
        markers = {"loading": r"loading|로딩|불러오|aria-busy|skeleton|spinner", "empty": r"empty|비어|없습니다|no results|결과가 없",
                   "error": r"error|오류|에러|실패|role=\"alert\"|aria-invalid", "success": r"success|완료|성공|보냈|sent|role=\"status\""}
        for state, rx in markers.items():
            if not re.search(rx, lower):
                fails.append(f"states: no '{state}' state found (data/form screens need loading, empty, error, success)")
    if has_markup and re.search(r"type=\"(email|url)\"|[\w.+-]+@[\w-]+\.[\w.]+", all_text) and \
            not re.search(r"overflow-wrap\s*:\s*(anywhere|break-word)|word-break\s*:\s*break-|\bbreak-(all|words)\b", all_text):
        fails.append("long-values: emails/URLs present but nothing lets long values wrap (overflow-wrap: anywhere)")
    if has_markup and re.search("[\uac00-\ud7a3]", all_text) and not re.search(r"word-break\s*:\s*keep-all|\bbreak-keep\b", all_text):
        fails.append("korean-line-break: Korean text without word-break: keep-all (headings break mid-word)")
    if re.search(r"class=\"[^\"]*\bclause\b", all_text) and not re.search(r"\.clause\s*\{[^}]*(display\s*:\s*inline-block|white-space\s*:\s*nowrap)", all_css):
        fails.append("clause-unit: .clause spans exist but .clause is not inline-block / nowrap, so lines can still break inside a clause")
    if has_markup and re.search(r"<button\b|class=\"[^\"]*\b(btn|button|badge|tag|chip|pill)\b", all_text) and not re.search(r"text-box(-trim)?\s*:", all_css):
        warns.append("optical-center: buttons/badges without text-box: trim-both cap alphabetic (render.py measures the real ink offset)")
    for blk in re.finditer(r"([^{}]+)\{([^{}]*text-box(?:-trim)?\s*:[^{}]*)\}", all_css):
        if re.search(r"display\s*:\s*(inline-)?flex", blk.group(2)):
            fails.append(f"text-box-on-flex: '{blk.group(1).strip()[:40]}' sets text-box on a flex box, which has no effect (use inline-block or a text span)")
    # spacing (references/spacing.md): gap over margin, values on the scale, fluid with clamp()
    SCALE = {0, 1, 2, 4, 8, 10, 12, 16, 20, 24, 32, 40, 44, 48, 64, 80, 96, 120, 128, 192, 256}
    margins, off = [], set()
    for m in re.finditer(r"(?<![\w-])(margin(?:-(?:top|bottom|left|right|block|inline)(?:-(?:start|end))?)?|padding(?:-\w+)?|gap|row-gap|column-gap)\s*:\s*([^;{}]+)", all_css):
        prop, val = m.group(1), m.group(2)
        if prop.startswith("margin") and re.search(r"(?<![\d.])[1-9][\d.]*(px|rem)", val) and "auto" not in val:
            margins.append(f"{prop}: {val.strip()[:24]}")
        blk = all_css[all_css.rfind("{", 0, m.start()): all_css.find("}", m.start())]
        if prop.startswith("padding") and re.search(r"text-box(-trim)?\s*:", blk):
            continue  # trimmed boxes add the trimmed leading back, so their padding is off-scale by design
        if "clamp(" not in val and "var(" not in val and "calc(" not in val:
            for n, unit in re.findall(r"(?<![\w.-])([\d.]+)(px|rem)\b", val):
                v = float(n) * (16 if unit == "rem" else 1)
                if v not in SCALE:
                    off.add(f"{v:g}px")
    tw_m = re.findall(r"(?<![\w-])-?m[tblrxyse]?-(?:\d+(?:\.\d)?|\[[^\]]+\])(?=[\s\"'`])|\bspace-[xy]-\d+", all_text)
    if len(margins) + len(tw_m) > 3:
        warns.append(f"spacing-margin: {len(margins) + len(tw_m)} margin-based spacings (e.g. {(margins + tw_m)[:3]}); put gap on the parent flex/grid instead")
    if off:
        warns.append(f"spacing-scale: off-scale values {sorted(off, key=lambda x: float(x[:-2]))[:8]} (scale: 4 8 10 12 16 20 24 32 40 48 64 80 96 120 128)")
    if has_markup and all_css.strip() and not re.search(r"(padding|gap|--[\w-]*(space|gap|pad|gutter)[\w-]*)\s*:[^;]*clamp\(", all_css):
        warns.append("spacing-fluid: no clamp() in padding/gap; use clamp(mobile, vw, desktop) instead of per-breakpoint values")
    if has_markup and "overflow-x: clip" not in all_text and "overflow-x:clip" not in all_text:
        warns.append("overflow-clip: html/body should carry overflow-x: clip")

    # duplicate labels: one target with several labels, or one label for several targets
    by_target, by_label = {}, {}
    for c in controls:
        lab = re.sub(r"\s+", " ", c["label"]).strip().lower()
        if not lab or not c["target"] or c["target"] in ("#", "submit"):
            continue
        by_target.setdefault(c["target"], set()).add(lab)
        by_label.setdefault(lab, set()).add(c["target"])
    dups = [f"target '{t}' has labels {sorted(l)}" for t, l in by_target.items() if len(l) > 1]
    dups += [f"label '{l}' goes to {sorted(t)}" for l, t in by_label.items() if len(t) > 1]

    state_prims = {p for sem, p in semantic.items() if SEMANTIC.search(sem)} - {p for sem, p in semantic.items() if not SEMANTIC.search(sem)}
    hue_buckets |= {b for n, b in token_hues if n not in state_prims and not (n in color_tokens and n not in semantic.values() and semantic)}
    accents = len(hue_buckets) + len(tw_families)
    off_scale = sorted(v for v in radius_vals if not v.startswith(("tw:", "token:")))
    radius_ok = len(radius_vals) <= radius_max and not off_scale
    real_gradients = [g for g in gradients if "gradient" not in g[2]]
    for g in gradients:
        (warns if "gradient" in g[2] else fails).append(f"gradient: {g[0]}  {g[1]}" + ("  (brand reason given)" if "gradient" in g[2] else " (no brand reason)"))
    if accents > max_accents:
        fails.append(f"accents: {accents} accent hue families > {max_accents}")
    if not radius_ok:
        fails.append(f"radius: {sorted(radius_vals)} not one scale" + (f"; literal values {off_scale}: use --radius-* tokens" if off_scale else ""))
    for d in dups:
        fails.append(f"duplicate-label: {d}")
    for i in inert:
        fails.append(f"inert: {i} does nothing (href=#, no handler)")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    rows = [("액센트 색", accents, f"≤{max_accents}", accents <= max_accents),
            ("radius 스케일 값", len(radius_vals), f"≤{radius_max}, 한 스케일", radius_ok),
            ("UI 크롬 이모지", len(emoji), "0", not emoji),
            ("브랜드 이유 없는 그라데이션", len(real_gradients), "0", not real_gradients),
            ("같은 의도의 중복 라벨", len(dups), "0", not dups),
            ("inert 컨트롤", len(inert), "0", not inert)]
    import unicodedata
    def pad(t, w):  # pad by display width so Hangul (2 cells) lines up in terminals
        t = str(t)
        return t + " " * max(0, w - sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in t))
    print(f"\n{pad('카운트 체크', 30)} {pad('값', 6)}{pad('기준', 16)}결과")
    for name, v, lim, ok in rows:
        print(f"  {pad(name, 28)} {pad(v, 6)}{pad(lim, 16)}{'ok' if ok else 'FAIL'}")
    print(f"\nresult: {'FAIL' if fails else 'PASS'}  ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
