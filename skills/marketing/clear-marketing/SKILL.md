---
name: clear-marketing
description: Marketing skill for clear, honest, conversion-focused copy. Avoids hype, fake urgency, and generic AI marketing language.
license: MIT
---

# Clear Marketing

## Principles
1. Audience first (real person, real situation).
2. Clarity over cleverness.
3. Evidence over hype.
4. No fake urgency or invented social proof.
5. Single clear CTA.
6. Honesty — do not invent features or results.

## Banned Patterns
- Unlock your potential / revolutionary / game-changing without substance
- Invented testimonials or numbers
- Multiple competing CTAs

## 실행할 코드
경로는 이 스킬 폴더 기준이다. 판매 페이지·소개글·SNS 문구를 쓴 뒤 실행한다.

```bash
python scripts/lint_copy.py <file.md|.html|.tsx> [...] [--max-cta 1]
```
- ERROR: 과장 표현(혁신적인, 게임체인저, revolutionary…), 가짜 긴급성(오늘만, 마감 임박…), 근거 없는 최상급(업계 최초, 1위…), CTA가 기준보다 많을 때. 고친 뒤 다시 실행해 exit 0을 확인한다.
- WARN: 수치 주장(300%, 1만 명…). 실제 근거가 있으면 남기고 출처를 붙인다. 근거가 없으면 지운다.
- 금지 목록은 `BANNED`에 추가해 확장한다.
