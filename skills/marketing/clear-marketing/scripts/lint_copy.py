#!/usr/bin/env python3
"""Lint marketing copy (md, txt, html) for hype, fake urgency, unproven claims and CTA count.

Usage: python lint_copy.py <file> [file ...] [--max-cta 1]
Exit 0 = clean, 1 = errors. Unproven claims are warnings: confirm evidence, then keep them.
"""
import re, sys

BANNED = [  # (pattern, reason) - hype or fake urgency
    (r"(?i)unlock (your )?(full )?potential", "hype"), (r"(?i)revolutionar(y|ize)", "hype"),
    (r"(?i)game[- ]?chang(er|ing)", "hype"), (r"(?i)next[- ]level", "hype"),
    (r"(?i)supercharge", "hype"), (r"(?i)seamless(ly)?", "hype"), (r"(?i)cutting[- ]edge", "hype"),
    (r"(?i)limited time only|act now|hurry|only \d+ left", "fake urgency"),
    (r"(?i)best in the world|#1 in", "unprovable claim"),
    (r"혁신적인|혁명적인|게임\s?체인저|차원이 다른|압도적인|역대급|끝판왕", "과장"),
    (r"지금 바로 놓치지|오늘만|마감 임박|단\s?\d+명|선착순\s?\d+", "가짜 긴급성"),
    (r"세계 최고|업계 최초|국내 유일|1위", "근거 없는 최상급"),
    (r"당신의 잠재력|한계를 넘어|무한한 가능성", "의미 없는 문구"),
]
CLAIM = re.compile(r"\d+(?:\.\d+)?\s?(%|배|명|만\s?명|x\b|times|users|customers|건)", re.I)
CTA_HTML = re.compile(r"<button\b|<a\b[^>]*class=\"[^\"]*(btn|button|cta)[^\"]*\"", re.I)
CTA_MD = re.compile(r"\[[^\]]*(구매|구입|다운로드|받기|시작|체험|가입|구독|신청|예약|Buy|Download|Get |Start|Sign up|Try|Subscribe)[^\]]*\]\(", re.I)


def main():
    args = sys.argv[1:]
    max_cta = 1
    if "--max-cta" in args:
        i = args.index("--max-cta"); max_cta = int(args[i + 1]); del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    errors = warns = 0
    for path in args:
        text = open(path, encoding="utf-8").read()
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            for pat, why in BANNED:
                m = re.search(pat, line)
                if m:
                    errors += 1; print(f"[ERROR] {path}:{n}  {why}: '{m.group(0)}'")
            for m in CLAIM.finditer(line):
                warns += 1; print(f"[WARN]  {path}:{n}  수치 주장 근거 확인: '{line.strip()[:60]}'")
        ctas = len(CTA_HTML.findall(text)) if path.lower().endswith((".html", ".htm", ".jsx", ".tsx")) else len(CTA_MD.findall(text))
        if ctas > max_cta:
            errors += 1; print(f"[ERROR] {path}  CTA {ctas}개 (최대 {max_cta}). 주 CTA 하나만 남기세요.")
        print(f"{path}: CTA {ctas}")
    print(f"errors: {errors}, warnings: {warns}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
