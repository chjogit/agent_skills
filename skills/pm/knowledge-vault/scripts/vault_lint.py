#!/usr/bin/env python3
"""Check a Markdown notes vault (Obsidian style) for broken links and missing properties. Standard library only.

Usage: python vault_lint.py <vault folder> [--require tags,created] [--ignore templates,.trash]
  FAIL  a [[wikilink]] or ![[embed]] whose target note or file does not exist
  FAIL  a link to a name that two notes share (ambiguous: the app picks one, the agent cannot)
  FAIL  frontmatter that opens with --- and never closes, or misses a --require property
  WARN  [[note#heading]] where the note has no such heading
  WARN  an orphan note (no links in, none out), an empty note, a created/date property that is not YYYY-MM-DD
Prints counts (notes, links, orphans) and one line per problem. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import os
import re
import sys

LINK = re.compile(r"(!?)\[\[([^\]|#^]*)(#[^\]|^]*)?(\^[^\]|]*)?(?:\|[^\]]*)?\]\]")
MDLINK = re.compile(r"\]\((?!https?:|mailto:|#)([^)\s]+\.md)(#[^)]*)?\)")
HEAD = re.compile(r"^#{1,6}\s+(.*?)\s*$", re.M)
DATE_KEYS = ("created", "date", "updated")


def frontmatter(text):
    if not text.startswith("---\n"):
        return {}, text, True
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text, False
    props = dict(re.findall(r"^([\w-]+):\s*(.*)$", text[4:end], re.M))
    return props, text[end + 4:], True


def main():
    args = sys.argv[1:]
    require, ignore = [], {"templates", ".trash", ".obsidian"}
    if "--require" in args:
        i = args.index("--require")
        require = [x for x in args[i + 1].split(",") if x]
        del args[i:i + 2]
    if "--ignore" in args:
        i = args.index("--ignore")
        ignore |= set(args[i + 1].split(","))
        del args[i:i + 2]
    if len(args) != 1 or not os.path.isdir(args[0]):
        print(__doc__)
        sys.exit(2)
    root = args[0]
    notes, other = {}, set()
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ignore]
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), root)
            if f.endswith(".md"):
                notes[rel] = open(os.path.join(d, f), encoding="utf-8").read()
            else:
                other.add(rel)
    by_name = {}
    for rel in notes:
        by_name.setdefault(os.path.splitext(os.path.basename(rel))[0].lower(), []).append(rel)
    files_by_name = {os.path.basename(o).lower(): o for o in other}
    fails, warns = [], []
    incoming = {rel: 0 for rel in notes}
    outgoing = {rel: 0 for rel in notes}
    n_links = 0
    heads = {rel: {h.strip().lower() for h in HEAD.findall(frontmatter(t)[1])} for rel, t in notes.items()}
    for rel, text in sorted(notes.items()):
        props, body, closed = frontmatter(text)
        if not closed:
            fails.append(f"{rel}: frontmatter opens with --- and never closes")
        for key in require:
            if not props.get(key, "").strip():
                fails.append(f"{rel}: missing property '{key}'")
        for key in DATE_KEYS:
            v = props.get(key, "").strip().strip("'\"")
            if v and not re.match(r"^\d{4}-\d{2}-\d{2}", v):
                warns.append(f"{rel}: {key} '{v}' is not YYYY-MM-DD")
        if not body.strip():
            warns.append(f"{rel}: empty note")
        lines = body.splitlines()
        for ln, line in enumerate(lines, 1):
            for embed, target, heading, _ in LINK.findall(line):
                target = target.strip()
                if not target:
                    continue
                n_links += 1
                name = os.path.splitext(os.path.basename(target))[0].lower() if target.endswith(".md") \
                    else os.path.basename(target).lower()
                if embed and "." in os.path.basename(target) and not target.endswith(".md"):
                    if name not in files_by_name and target not in other:
                        fails.append(f"{rel}:{ln}: embed ![[{target}]] has no file")
                    continue
                hits = [r for r in notes if os.path.splitext(r)[0].lower() == target.lower()] or by_name.get(name, [])
                if not hits:
                    fails.append(f"{rel}:{ln}: [[{target}]] points to no note")
                    continue
                if len(hits) > 1:
                    fails.append(f"{rel}:{ln}: [[{target}]] matches {len(hits)} notes: {', '.join(hits)}")
                    continue
                outgoing[rel] += 1
                incoming[hits[0]] += 1
                if heading and heading[1:].strip().lower() not in heads[hits[0]]:
                    warns.append(f"{rel}:{ln}: [[{target}{heading}]]: no such heading")
            for target, _ in MDLINK.findall(line):
                n_links += 1
                path = os.path.normpath(os.path.join(os.path.dirname(rel), target))
                if path not in notes:
                    fails.append(f"{rel}:{ln}: ({target}) points to no note")
                else:
                    outgoing[rel] += 1
                    incoming[path] += 1
    orphans = [r for r in notes if not incoming[r] and not outgoing[r]]
    for r in sorted(orphans):
        warns.append(f"{r}: orphan (no links in or out)")
    print(f"notes {len(notes)}, files {len(other)}, links {n_links}, orphans {len(orphans)}")
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
