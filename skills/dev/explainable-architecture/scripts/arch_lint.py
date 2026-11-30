#!/usr/bin/env python3
"""Lint architecture diagrams (Mermaid flowchart/graph and C4) and their ADRs.

Usage: python arch_lint.py <doc.md | diagram.mmd | dir> [...] [--adr-dir docs/adr]
Checks per diagram:
  %% level: context|container|component declared (C4Context/C4Container/C4Component also count)
  box count within the level budget (context 10, container 15, component 20; FAIL above 1.5x)
  every arrow labelled; at container/component level every label says 동기/비동기 (sync/async)
  async or external calls say what happens on failure (WARN)
  every decision node ({ } rhombus) carries an ADR number, and that ADR exists with
  '문제 / 선택 / 버린 대안' (Context / Decision / Alternatives) sections; rejected options give a reason
Delta view (%% view: delta): every box is marked added/removed/changed/moved/kept (:::added or
  'class a,b added'), and at least one box is not 'kept' (FAIL otherwise).
Document-wide: at least one context diagram (WARN).
Exit 0 = pass, 1 = fail.
"""
import os, re, sys

LIMIT = {"context": 10, "container": 15, "component": 20}
SKIP = re.compile(r"^\s*(flowchart|graph|subgraph|end\b|classDef|class\s|style\s|click\s|linkStyle|direction|%%|title\s|accTitle|accDescr|C4|UpdateLayoutConfig|UpdateRelStyle|UpdateElementStyle)")
ARROW = re.compile(r"(?P<inline>(?:--|==|-\.)\s+(?P<itext>[^|>]+?)\s+(?:-->|==>|\.->|---|===))"
                   r"|(?P<plain><?(?:-{2,}>|={2,}>|-\.+->|-{3,}|={3,}|<-->)(?:\s*\|(?P<ptext>[^|]*)\|)?)")
NODE = re.compile(r"([A-Za-z_][\w-]*)\s*(\{\{[^}]*\}\}|\{[^}]*\}|\[\[[^\]]*\]\]|\[\([^)]*\)\]|\(\[[^\]]*\]\)|\(\([^)]*\)\)|\[[^\]]*\]|\([^)]*\)|>[^\]]*\])")
ID = re.compile(r"^\s*([A-Za-z_][\w-]*)")
C4_NODE = re.compile(r"^\s*(Person|Person_Ext|System|System_Ext|SystemDb|SystemDb_Ext|SystemQueue|SystemQueue_Ext|Container|Container_Ext|ContainerDb|ContainerDb_Ext|ContainerQueue|ContainerQueue_Ext|Component|Component_Ext|ComponentDb|ComponentQueue)\s*\(\s*([\w-]+)\s*,\s*\"([^\"]*)\"")
C4_REL = re.compile(r"^\s*(?:Bi)?Rel(?:_[A-Za-z]+)?\s*\(\s*([\w-]+)\s*,\s*([\w-]+)\s*(?:,\s*\"([^\"]*)\")?(?:\s*,\s*\"([^\"]*)\")?")
SYNC = re.compile(r"동기|비동기|\bsync\b|\basync\b|synchronous|asynchronous", re.I)
ASYNC = re.compile(r"비동기|\basync\b|asynchronous|event|이벤트|queue|큐|webhook|cron|스케줄", re.I)
FAILURE = re.compile(r"실패|fail|retry|재시도|fallback|대체|timeout|타임아웃|DLQ|롤백|rollback|캐시", re.I)
EXTERNAL = re.compile(r"외부|external|third.?party|\bext\b", re.I)
ADR_REF = re.compile(r"ADR-(\d{3,4})")
CLS_INLINE = re.compile(r"([A-Za-z_][\w-]*)\s*(?:\{\{[^}]*\}\}|\{[^}]*\}|\[\[[^\]]*\]\]|\[\([^)]*\)\]|\(\[[^\]]*\]\)|\(\([^)]*\)\)|\[[^\]]*\]|\([^)]*\)|>[^\]]*\])?:::([\w-]+)")
CLS_LINE = re.compile(r"(?m)^\s*class\s+([\w,\s-]+?)\s+([\w-]+)\s*;?\s*$")
DELTA = ("added", "removed", "changed", "moved", "kept")


def delta_marks(src):
    marks = {}
    body = "\n".join(l.split("%%")[0] for l in src.splitlines())
    for m in CLS_INLINE.finditer(body):
        marks.setdefault(m.group(1), set()).add(m.group(2))
    for m in CLS_LINE.finditer(body):
        for n in re.split(r"[,\s]+", m.group(1).strip()):
            marks.setdefault(n, set()).add(m.group(2))
    return {k: v & set(DELTA) for k, v in marks.items()}


def diagrams(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    if path.endswith((".mmd", ".mermaid")):
        return text, [(1, text)]
    out = []
    for m in re.finditer(r"```mermaid[^\n]*\n(.*?)```", text, re.S):
        out.append((text.count("\n", 0, m.start()) + 1, m.group(1)))
    return text, out


def parse(src):
    nodes, edges, decisions = {}, [], []
    kind = re.search(r"^\s*(C4Context|C4Container|C4Component|C4Dynamic|C4Deployment|flowchart|graph)", src, re.M)
    kind = kind.group(1) if kind else ""
    for raw in src.splitlines():
        line = raw.split("%%")[0].rstrip()
        if not line.strip():
            continue
        if kind.startswith("C4"):
            n = C4_NODE.match(line)
            if n:
                nodes[n.group(2)] = (n.group(3), "ext" if n.group(1).endswith("_Ext") else n.group(1))
            r = C4_REL.match(line)
            if r:
                edges.append((r.group(1), r.group(2), " ".join(x for x in (r.group(3), r.group(4)) if x)))
            continue
        if SKIP.match(line):
            continue
        for stmt in line.split(";"):
            for nm in NODE.finditer(stmt):
                shape = nm.group(2)
                label = shape.strip("[](){}>/\\ ")
                nodes[nm.group(1)] = (label, "decision" if shape.startswith("{") and not shape.startswith("{{") else "box")
                if shape.startswith("{") and not shape.startswith("{{"):
                    decisions.append((nm.group(1), label))
            parts, last, labels = [], 0, []
            for am in ARROW.finditer(stmt):
                parts.append(stmt[last:am.start()]); last = am.end()
                labels.append((am.group("itext") or am.group("ptext") or "").strip())
            if not labels:
                for i in ID.findall(stmt):
                    nodes.setdefault(i, (i, "box"))
                continue
            parts.append(stmt[last:])
            ids = [[x for x in (ID.match(p.strip()) for p in seg.split("&")) if x] for seg in parts]
            ids = [[x.group(1) for x in seg] for seg in ids]
            for k, lab in enumerate(labels):
                for a in ids[k]:
                    for b in ids[k + 1]:
                        nodes.setdefault(a, (a, "box")); nodes.setdefault(b, (b, "box"))
                        edges.append((a, b, lab))
    return kind, nodes, edges, list(dict.fromkeys(decisions))


def adr_sections(text):
    head = lambda rx: re.search(rf"(?im)^#+\s*.*({rx}).*$", text)
    sec = {"problem": head(r"문제|context|problem|배경"), "decision": head(r"선택|decision|결정"),
           "alternatives": head(r"대안|alternative|rejected|버린|포기")}
    missing = [k for k, v in sec.items() if not v]
    reasons_ok = True
    if sec["alternatives"]:
        body = text[sec["alternatives"].end():]
        body = re.split(r"(?m)^#+\s", body)[0]
        items = [l for l in body.splitlines() if l.strip().startswith(("-", "*"))]
        reasons_ok = bool(items) and all(re.search(r"[:：—]\s*\S{2,}|이유|때문|because|so that|라서|해서", l) for l in items)
    return missing, reasons_ok


def find_adr(num, doc_text, doc_path, adr_dir):
    m = re.search(rf"(?m)^(#+)\s*ADR-{num}\b.*$", doc_text)
    if m:
        level = len(m.group(1))
        rest = doc_text[m.end():]
        stop = re.search(rf"(?m)^#{{1,{level}}}\s", rest)
        return f"{os.path.basename(doc_path)}#ADR-{num}", m.group(0) + "\n" + (rest[:stop.start()] if stop else rest)
    roots = [adr_dir] if adr_dir else []
    base = os.path.dirname(os.path.abspath(doc_path))
    roots += [os.path.join(base, "docs", "adr"), os.path.join(base, "adr"), base]
    for r in roots:
        if r and os.path.isdir(r):
            for f in sorted(os.listdir(r)):
                if re.match(rf"(?i)ADR-?{num}\b", f) and f.endswith(".md"):
                    p = os.path.join(r, f)
                    return os.path.relpath(p), open(p, encoding="utf-8").read()
    return None, None


def main():
    args = sys.argv[1:]
    adr_dir = None
    if "--adr-dir" in args:
        i = args.index("--adr-dir"); adr_dir = args[i + 1]; del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    paths = []
    for a in args:
        if os.path.isdir(a):
            for d, dns, fns in os.walk(a):
                dns[:] = [x for x in dns if x not in ("node_modules", ".git")]
                paths += [os.path.join(d, f) for f in sorted(fns) if f.endswith((".md", ".mmd", ".mermaid"))]
        else:
            paths.append(a)
    fails, warns, levels_seen, n_diagrams = [], [], set(), 0
    for path in paths:
        doc, blocks = diagrams(path)
        for start, src in blocks:
            n_diagrams += 1
            where = f"{os.path.relpath(path)}:{start}"
            kind, nodes, edges, decisions = parse(src)
            lv = re.search(r"%%\s*level\s*:\s*(\w+)", src)
            level = (lv.group(1).lower() if lv else {"C4Context": "context", "C4Container": "container", "C4Component": "component"}.get(kind))
            if level not in LIMIT:
                fails.append(f"{where}: no '%% level: context|container|component' (one diagram = one level)")
            else:
                levels_seen.add(level)
                n = len([k for k, v in nodes.items() if v[1] != "decision"])
                if n > LIMIT[level] * 1.5:
                    fails.append(f"{where}: {n} boxes at {level} level (budget {LIMIT[level]}); split it or zoom out")
                elif n > LIMIT[level]:
                    warns.append(f"{where}: {n} boxes at {level} level (budget {LIMIT[level]})")
            for a, b, lab in edges:
                label = nodes.get(a, (a,))[0] + " → " + nodes.get(b, (b,))[0]
                if not lab:
                    fails.append(f"{where}: arrow {label} has no label (what flows?)"); continue
                if level in ("container", "component") and not SYNC.search(lab):
                    fails.append(f"{where}: arrow {label} '{lab}' does not say 동기/비동기")
                ext = any(nodes.get(x, ("", ""))[1] == "ext" or EXTERNAL.search(nodes.get(x, ("",))[0]) for x in (a, b))
                if (ASYNC.search(lab) or ext) and not FAILURE.search(lab):
                    warns.append(f"{where}: arrow {label} '{lab}' does not say what happens on failure")
            if re.search(r"%%\s*view\s*:\s*delta\b", src):
                marks = delta_marks(src)
                boxes = [k for k, v in nodes.items() if v[1] != "decision"]
                bare = [nodes[k][0] for k in boxes if not marks.get(k)]
                if bare:
                    fails.append(f"{where}: delta view: {len(bare)} box(es) not marked added/removed/changed/moved/kept: {', '.join(bare[:5])}")
                if boxes and all(marks.get(k, set()) <= {"kept"} for k in boxes):
                    fails.append(f"{where}: delta view but nothing is added/removed/changed/moved")
            refs = ADR_REF.findall(src)
            for node, lab in decisions:
                if not ADR_REF.search(lab) and not re.search(rf"%%\s*adr\s*:\s*ADR-\d+\s*(?:for|→|:)?\s*{re.escape(node)}\b", src):
                        fails.append(f"{where}: decision '{lab}' has no ADR number (ADR-0001 in the label or '%% adr: ADR-0001 for {node}')")
            for num in dict.fromkeys(refs):
                name, text = find_adr(num, doc, path, adr_dir)
                if not text:
                    fails.append(f"{where}: ADR-{num} is referenced but not found (docs/adr/ADR-{num}-*.md or a '# ADR-{num}' heading)")
                    continue
                missing, reasons = adr_sections(text)
                if missing:
                    fails.append(f"{name}: missing sections {missing} (문제 상황 / 선택한 구조 / 포기한 대안과 이유)")
                elif not reasons:
                    warns.append(f"{name}: rejected alternatives listed without a reason")
    if n_diagrams == 0:
        fails.append("no Mermaid diagrams found")
    elif "context" not in levels_seen:
        warns.append("no context-level diagram: start with system context (users, this system, external systems)")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"diagrams: {n_diagrams}, levels: {sorted(levels_seen)}  result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
