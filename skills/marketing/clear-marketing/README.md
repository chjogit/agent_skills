# clear-marketing

판매 페이지·소개글·SNS 홍보 문구를 쓰거나 고칠 때 사용. 실제 사람과 상황에서 출발해 영리함보다 명확함, 과장보다 근거로 쓰고, 가짜 긴급성과 지어낸 후기·숫자를 빼고, CTA를 하나로 둔 뒤 lint_copy.py로 과장·가짜 긴급성·근거 없는 최상급·CTA 개수·수치 주장을 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="clear-marketing 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** VocalTuner 판매 페이지 소개 문구를 써 줘.

### 적용 전: 과장으로 채운 문구

'혁신', '차원이 다른', '업계 최초', 근거 없는 수치, 가짜 마감, 버튼 4개.

예제: [`examples/before/landing.md`](examples/before/landing.md)

```console
$ python3 scripts/lint_copy.py examples/before/landing.md
[ERROR] examples/before/landing.md:3  과장: '차원이 다른'
[ERROR] examples/before/landing.md:3  의미 없는 문구: '당신의 잠재력'
[ERROR] examples/before/landing.md:4  근거 없는 최상급: '업계 최초'
[WARN]  examples/before/landing.md:4  수치 주장 근거 확인: '업계 최초 블록 편집, 10배 빠른 작업 속도.'
[ERROR] examples/before/landing.md:5  과장: '압도적인'
[WARN]  examples/before/landing.md:5  수치 주장 근거 확인: '5,000명의 프로듀서가 선택한 압도적인 플러그인!'
[ERROR] examples/before/landing.md:7  가짜 긴급성: '오늘만'
[WARN]  examples/before/landing.md:7  수치 주장 근거 확인: '오늘만 50% 할인, 선착순 100명! 지금 바로 놓치지 마세요.'
[WARN]  examples/before/landing.md:7  수치 주장 근거 확인: '오늘만 50% 할인, 선착순 100명! 지금 바로 놓치지 마세요.'
[ERROR] examples/before/landing.md  CTA 3개 (최대 1). 주 CTA 하나만 남기세요.
examples/before/landing.md: CTA 3
errors: 6, warnings: 4
```

→ exit **1**

### 적용 후: 무엇을 하는지 말하는 문구

무엇을 고치고(음정과 박자), 무엇을 지키며(음색), 어디서 도는지(Studio One, VST3·ARA, Windows). 행동은 하나.

예제: [`examples/after/landing.md`](examples/after/landing.md)

```console
$ python3 scripts/lint_copy.py examples/after/landing.md
examples/after/landing.md: CTA 1
errors: 0, warnings: 0
```

→ exit **0**

### 달라진 점

- 과장·가짜 긴급성·근거 없는 최상급 오류 5건에서 0건이 되었다.
- CTA가 3개에서 1개로 줄었다.
- 근거를 댈 수 없는 수치(10배, 5,000명)를 지웠다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/marketing/clear-marketing
python3 scripts/lint_copy.py examples/before/landing.md
python3 scripts/lint_copy.py examples/after/landing.md
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill clear-marketing
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`clear-marketing/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py clear-marketing</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
