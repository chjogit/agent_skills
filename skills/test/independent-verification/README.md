# independent-verification

어떤 작업이든 완료를 보고하기 직전에 사용. 결정적 검사와 독립 측정, 같은 입력의 A/B 비교, 자기 작업 반박 검토를 하고, 사람이 받는 결과물을 받는 그대로 열어 의도 이탈을 없앤 뒤, verify.py run으로 검사를 실행해 기록하고 verify.py check로 빈칸·처리 안 된 이탈을 막는다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="independent-verification 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 할인 금액 계산 버그를 고치고 끝났다고 알려 줘.

### 적용 전: 검사 없이 '완료' 보고

에이전트는 '잘 동작합니다'라고 보고했다. 같은 코드에 테스트를 실제로 돌리면, 반올림과 범위 검사가 틀려 있다.

예제: [`examples/before/report.txt`](examples/before/report.txt), [`examples/before/price.py`](examples/before/price.py)

```console
$ python3 scripts/verify.py run --cmd "python3 -m unittest discover -s examples/before" --out examples/before/verification.md
FAIL  (0.1s)  python3 -m unittest discover -s examples/before
report: ./examples/before/verification.md  (fill it, then: python verify.py check examples/before/verification.md)
```

→ exit **1**

```console
$ python3 -m unittest discover -s examples/before 2>&1 | grep -E '^(FAIL|AssertionError)'
FAIL: test_rejects_over_100_percent (test_price.DiscountTest.test_rejects_over_100_percent)
AssertionError: ValueError not raised
FAIL: test_rounds_half_up_to_100_won (test_price.DiscountTest.test_rounds_half_up_to_100_won)
AssertionError: 28000.0 != 28100
FAILED (failures=2)
```

→ exit **0**

### 적용 후: 검사를 돌린 뒤의 보고

고친 뒤 같은 테스트를 다시 돌려 통과를 확인했다. 보고서에는 요청 원문, 받는 사람이 보는 결과물, 그 안의 의도 이탈과 처리가 남고, check가 빈칸을 막는다.

예제: [`examples/after/price.py`](examples/after/price.py), [`examples/after/report.md`](examples/after/report.md)

```console
$ python3 scripts/verify.py run --cmd "python3 -m unittest discover -s examples/after" --out examples/after/verification.md
PASS  (0.1s)  python3 -m unittest discover -s examples/after
report: ./examples/after/verification.md  (fill it, then: python verify.py check examples/after/verification.md)
```

→ exit **0**

```console
$ python3 scripts/verify.py check examples/after/report.md
result: PASS (0 fail)  examples/after/report.md
```

→ exit **0**

### 달라진 점

- '잘 동작합니다'라는 말 대신 exit code와 출력이 증거로 남는다.
- 파이썬 round()의 은행가 반올림(28,050 → 28,000)이 테스트로 드러났다.
- 의도 이탈: 받는 사람이 보는 값(28100.0원)까지 확인해 없앴다. 처리하지 않은 이탈이나 빈칸이 남은 보고서는 check가 exit 1로 막는다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/test/independent-verification
python3 scripts/verify.py run --cmd "python3 -m unittest discover -s examples/before" --out examples/before/verification.md
python3 -m unittest discover -s examples/before 2>&1 | grep -E '^(FAIL|AssertionError)'
python3 scripts/verify.py run --cmd "python3 -m unittest discover -s examples/after" --out examples/after/verification.md
python3 scripts/verify.py check examples/after/report.md
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill independent-verification
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`independent-verification/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py independent-verification</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
