#!/usr/bin/env python3
"""Task Contract + progress.md helper.

Usage:
  python progress.py init  [--file progress.md] [--goal "..."]   create the contract skeleton
  python progress.py check [--file progress.md] [--claude CLAUDE.md]
      contract fields filled? "Done when" verifiable? next action present? root CLAUDE.md short?
  python progress.py attempt "<error or approach>" [--file progress.md]
      log a failed attempt. Exit 1 = STOP (same error seen 2x, or same approach failed 3x)
  python progress.py drop "<approach>" "<reason>" [--file progress.md]
      record a withdrawn approach so it is not retried
Exit 0 = ok, 1 = check failed or stop rule triggered.
"""
import datetime, hashlib, re, sys

TEMPLATE = """# Progress

## Task Contract
- Goal: {goal}
- Constraints:
- Deliverable:
- 고정할 것: (원칙·역할·경계·인터페이스·평가 기준처럼 바꾸면 결과의 의미가 바뀌는 것)
- 변수로 둘 것: (색 값·구현·라이브러리·파라미터처럼 갈아 끼워도 되는 것)
- Done when:
  - [ ] (검증 가능한 조건: 실행할 명령, 수치, 파일)
- 막히면: 멈추고 이 파일 '열린 위험'에 기록

## 현재 단계

## 결정과 이유

## 산출물

## 열린 위험

## 다음 행동

## 시도 기록
<!-- attempt: 날짜 | 키 | 내용 -->

## 철회한 접근
"""
VERIFIABLE = re.compile(r"`[^`]+`|\d|<=|>=|[<>%]|통과|이상|이하|미만|초과|존재|생성됨|\.\w{2,4}\b"
                        r"|\b(exit|pass|test|lint|build|check|LUFS)\b", re.I)


def opt(args, name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default


def section(text, title):
    m = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else None


def field(text, name):
    m = re.search(rf"^- {name}:[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else None


def key(s):
    norm = re.sub(r"\d+|0x[0-9a-f]+|/[\w./-]+|'[^']*'|\"[^\"]*\"", "#", s.lower())
    return hashlib.sha1(re.sub(r"\s+", " ", norm).strip().encode()).hexdigest()[:8]


def main():
    args = sys.argv[1:]
    path = opt(args, "--file", "progress.md")
    if not args:
        print(__doc__); sys.exit(2)
    cmd = args.pop(0)
    if cmd == "init":
        goal = opt(args, "--goal", "")
        try:
            open(path, "x", encoding="utf-8").write(TEMPLATE.format(goal=goal))
            print(f"created {path}")
        except FileExistsError:
            print(f"{path} exists, read it first (resume rule)"); sys.exit(1)
        return
    text = open(path, encoding="utf-8").read()
    if cmd == "check":
        claude = opt(args, "--claude", "CLAUDE.md")
        fails = [f"contract '{f}' is empty" for f in ("Goal", "Deliverable") if not field(text, f)]
        done = re.search(r"^- Done when:(.*?)(?=^- \S|^## |\Z)", text, re.S | re.M)
        items = [l for l in (done.group(1).splitlines() if done else []) if l.strip().startswith("- [")]
        real = [l for l in items if "검증 가능한 조건" not in l]
        if not real:
            fails.append("'Done when' has no condition")
        for l in real:
            if not VERIFIABLE.search(l):
                fails.append(f"'Done when' not verifiable (add a command, number or file): {l.strip()}")
        for f in ("고정할 것", "변수로 둘 것"):
            v = field(text, f)
            if v is None:
                print(f"[WARN] contract has no '- {f}:' line (separate what stays fixed from what may change)")
            elif not v or v.startswith("("):
                fails.append(f"contract '{f}' is empty")
        if not section(text, "다음 행동"):
            fails.append("'다음 행동' is empty")
        try:
            n = len(open(claude, encoding="utf-8").read().splitlines())
            if n > 50:
                fails.append(f"{claude} is {n} lines; keep the root map near 40 and point to detail docs")
        except FileNotFoundError:  # no CLAUDE.md in this project: nothing to size-check
            pass
        open_done = sum(1 for l in real if l.strip().startswith("- [ ]"))
        print(f"done-when: {len(real) - open_done}/{len(real)} checked")
        for f in fails:
            print(f"[FAIL] {f}")
        print("result:", "FAIL" if fails else "PASS")
        sys.exit(1 if fails else 0)
    if cmd == "attempt":
        what = " ".join(args)
        k = key(what)
        prior = re.findall(rf"<!-- attempt: [^|]+\| {k} \|", text)
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        line = f"<!-- attempt: {stamp} | {k} | {what[:120]} -->\n- {stamp} 실패: {what[:120]}"
        text = re.sub(r"(## 시도 기록\s*\n(?:<!--.*?-->\n)?)", lambda m: m.group(1) + line + "\n", text, count=1, flags=re.S)
        open(path, "w", encoding="utf-8").write(text)
        n = len(prior) + 1
        print(f"attempt #{n} for this error/approach (key {k})")
        if n >= 2:
            print("STOP: same failure twice. Report what was tried and ask before retrying."
                  + (" (3rd strike: drop this approach)" if n >= 3 else ""))
            sys.exit(1)
        return
    if cmd == "drop":
        approach, reason = args[0], " ".join(args[1:])
        text = text.rstrip() + f"\n- {approach}: {reason}\n"
        open(path, "w", encoding="utf-8").write(text)
        print("recorded withdrawn approach")
        return
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    main()
