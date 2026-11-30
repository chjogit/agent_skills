# product-clarity

기능·제품·페이지를 기획하거나 요구사항을 정리할 때, 만들기 전에 사용. 성공 지표 하나, 하는 것(작게), 하지 않는 것, 실행해서 확인할 수 있는 완료 조건을 쓰고 spec_lint.py로 검사한다. 범위가 늘어나는 요청은 그 자리에서 되묻는다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="product-clarity 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** VocalTuner 사용자용 웹 화면 기획을 정리해 줘.

### 적용 전: 하고 싶은 것을 다 적은 기획

기능 7개, 성공 기준 없음, 하지 않을 것 없음. '빨리, 완성도 높게'는 확인할 수 없다.

예제: [`examples/before/spec.md`](examples/before/spec.md)

```console
$ python3 scripts/spec_lint.py examples/before/spec.md
sections: none  scope items: 0  non-goals: 0  acceptance: 0
[WARN] vague: ['빨리', '완성도 높', '잘', '최대한'] elsewhere in the spec
[FAIL] metric: no success-metric section (one number that says this worked)
[FAIL] non-goals: no '하지 않는 것' section; say what this will not do
[FAIL] acceptance: no acceptance criteria (write them before building)
[FAIL] no recognised sections (성공 지표 / 하는 것 / 하지 않는 것 / 완료 조건)
result: FAIL (4 fail, 1 warn)
```

→ exit **1**

### 적용 후: 작고 끝낼 수 있는 기획

성공 지표 하나, 하는 것 두 개, 이번에 하지 않는 것 목록, 구현 전에 정한 완료 조건.

예제: [`examples/after/spec.md`](examples/after/spec.md), [`examples/after/tickets.md`](examples/after/tickets.md)

```console
$ python3 scripts/spec_lint.py examples/after/spec.md
sections: metric, scope, nongoals, accept  scope items: 2  non-goals: 1  acceptance: 3
result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/tickets_check.py examples/after/spec.md examples/after/tickets.md
tickets 3, spec conditions 3, covered 3
  step 1 (start now): T1 구매 메일로 키 조회 (API + 화면 한 줄)
  step 2: T2 구매 기록 없음 안내, T3 PC 해제
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 범위를 '대시보드 전체'에서 '라이선스 조회와 PC 해제' 두 가지로 줄였다.
- 성공을 숫자 하나(인증 문의 주 12건 → 4건 이하)로 판단한다.
- 빠진 기능 다섯 가지는 '하지 않는 것'에 적어, 범위가 다시 늘어나는 것을 막는다.
- 완료 조건 3개가 모두 테스트 경로나 화면 문구로 확인된다. '최대한 빨리, 완성도 높게'는 사라졌다.
- 완료 조건 3개를 티켓 3개로 나눴다. T1을 먼저, T2와 T3은 그 뒤에 함께 할 수 있다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/pm/product-clarity
python3 scripts/spec_lint.py examples/before/spec.md
python3 scripts/spec_lint.py examples/after/spec.md
python3 scripts/tickets_check.py examples/after/spec.md examples/after/tickets.md
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill product-clarity
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`product-clarity/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py product-clarity</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
