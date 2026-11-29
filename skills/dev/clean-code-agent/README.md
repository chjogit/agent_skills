# clean-code-agent

코드를 새로 쓰거나 리팩터링·리뷰할 때 사용. 이름이 의도를 말하게, 함수는 한 가지 일만, 실패는 조용히 삼키지 않게 고치고, code_health.py로 긴 함수·깊은 중첩·조용한 실패를 잡은 뒤 code_health.py same으로 리팩터링 전후 동작이 같은지 확인한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="clean-code-agent 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 결제된 주문의 매출 합계를 계산해 줘.

### 적용 전: 한 함수에 다 넣은 코드

이름이 뜻을 말하지 않고, 모르는 쿠폰은 except: pass로 조용히 삼킨다.

예제: [`examples/before/report.py`](examples/before/report.py)

```console
$ python3 scripts/code_health.py examples/before/report.py
[WARN] examples/before/report.py:3 proc(): deep-nesting: 4 levels
[WARN] examples/before/report.py:3 proc(): vague-name: 'proc' does not say what it returns or does
[WARN] examples/before/report.py:4 proc(): vague-name: variable 'r'
[WARN] examples/before/report.py:17 proc(): vague-name: variable 'r'
[FAIL] examples/before/report.py:15: silent-failure: bare `except:` catches everything, including typos and Ctrl+C
result: FAIL (1 fail, 4 warn)
```

→ exit **1**

```console
$ python3 examples/before/report.py examples/orders.json
51000
```

→ exit **0**

### 적용 후: 이름이 의도를 말하는 코드

함수 하나에 일 하나. 모르는 쿠폰은 경고를 남기고 정가로 계산한다.

예제: [`examples/after/report.py`](examples/after/report.py)

```console
$ python3 scripts/code_health.py examples/after/report.py
result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/code_health.py same "python3 examples/before/report.py examples/orders.json" "python3 examples/after/report.py examples/orders.json"
before: exit 0, stdout 6 chars   after: exit 0, stdout 6 chars
[INFO] stderr differs (warnings may be new on purpose):
  after: warning: unknown coupon 'BAD', charged full price
result: PASS
```

→ exit **0**

### 달라진 점

- bare except(FAIL)가 사라지고, 4단계 중첩과 proc·r 같은 모호한 이름이 정리됐다(FAIL 1 → 0, WARN 4 → 0).
- code_health.py same으로 확인: 출력(51000)과 종료 코드가 같다. 동작을 바꾸지 않고 구조만 바꿨다.
- 잘못된 쿠폰 'BAD'가 이제 경고로 드러난다. 전에는 except: pass에 묻혔다.
- 쿠폰 할인율이 코드 중간이 아니라 표 한 곳(COUPON_RATE)에 있다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/clean-code-agent
python3 scripts/code_health.py examples/before/report.py
python3 examples/before/report.py examples/orders.json
python3 scripts/code_health.py examples/after/report.py
python3 scripts/code_health.py same "python3 examples/before/report.py examples/orders.json" "python3 examples/after/report.py examples/orders.json"
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill clean-code-agent
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`clean-code-agent/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py clean-code-agent</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
