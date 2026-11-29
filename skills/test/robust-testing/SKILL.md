---
name: robust-testing
description: 테스트를 쓰거나 고칠 때, 기능 구현 뒤 게이트로 사용. 구현이 아니라 사용자에게 보이는 행동을 검사하고 실패하면 무엇이 왜 깨졌는지 말하게 쓴 뒤, brittle_tests.py로 assertion 없는 테스트·호출만 확인하는 테스트·비공개 멤버 검사·sleep을, flaky_runs.py로 여러 번 돌려 결과가 흔들리는 테스트를 잡는다.
license: MIT
---

# Robust Testing

테스트는 코드가 어떻게 생겼는지가 아니라 **사용자에게 무엇이 보이는지**를 지킨다. 리팩터링에는 깨지지 않고, 버그에는 깨진다.

**고정할 것**: 지킬 행동(입력 → 사용자에게 보이는 결과), 실패 메시지가 무엇이 깨졌는지 말할 것, 같은 코드·같은 입력이면 같은 결과.
**변수로 둘 것**: 테스트 프레임워크, 픽스처 구성, 단위/통합 비율, 반복 실행 횟수.

## 원칙

| 원칙 | 구체적으로 |
|---|---|
| 보이는 행동을 검사한다 | 반환값, 화면, 응답, 저장된 결과. `_items` 같은 내부 상태는 보지 않는다 |
| Arrange-Act-Assert | 준비, 한 번의 행동, 결과 확인이 눈에 보이게 나뉜다 |
| 실패가 이유를 말한다 | 테스트 이름이 행동을 말하고(`test_total_includes_tax`), assert가 기대값을 적는다 |
| 비용이 비슷하면 통합 | 모의 객체를 여러 겹 쌓느니 실제 객체로 |
| 호출 확인만 하는 테스트 금지 | 호출 확인은 외부 시스템 경계(결제, 메일 발송)에서 결과 검사와 함께만 |
| 결과가 흔들리지 않는다 | 실제 시간·sleep·순서 없는 컬렉션 순서·전역 상태에 기대지 않는다 |

## 절차

1. **지킬 행동을 적는다**: "세금 포함 합계", "빈 장바구니는 0", "잘못된 입력 거부"처럼.
2. **행동마다 테스트 하나**: 경계값과 잘못된 입력을 함께.
3. **깨뜨려 본다**: 구현을 일부러 틀리게 바꿔 테스트가 실패하는지 본다. 실패하지 않으면 그 테스트는 아무것도 지키지 않는다.
4. **검사**: `brittle_tests.py`와 `flaky_runs.py`가 exit 0.

## 의도 이탈 제거

- **받는 그대로**: 테스트를 받는 사람은 코드가 아니라 **CI와 터미널에 찍히는 결과**를 본다. 테스트를 실제로 돌려 출력을 읽고, 구현을 일부러 틀리게 바꿨을 때 실패 메시지만 보고 무엇이 깨졌는지 알 수 있는지 확인한다.
- 요청에 없던 테스트(구현 세부를 따라가는 테스트, 스냅샷만 있는 테스트, 건너뛰기·`xfail`로 숨긴 실패)는 `→ 없앰` 또는 `→ 명세에 추가: 이유`.
- 사람이 먼저 찾은 흔들리는 테스트나 거짓 통과는 그 종류를 잡는 규칙을 `brittle_tests.py`에 더한다.

## 검사

경로는 이 스킬 폴더 기준이다. 테스트를 쓰거나 고친 뒤 실행한다.

```bash
python scripts/brittle_tests.py <tests_dir> [...]
python scripts/flaky_runs.py "pytest -q -rA tests" [--runs 5] [--cwd DIR]
python scripts/flaky_runs.py "npx vitest run --reporter=verbose" --runs 5
```

| 항목 | 도구 | 판정 |
|---|---|---|
| assertion이 없는 테스트 | `brittle_tests.py` | FAIL |
| 호출 여부만 확인(`assert_called*`, `toHaveBeenCalled*`) | `brittle_tests.py` | FAIL |
| 비공개 멤버(`obj._x`)를 검사, 스냅샷만 있음 | `brittle_tests.py` | FAIL |
| 실제 `sleep`·타이머 사용 | `brittle_tests.py` | FAIL |
| 같은 명령을 여러 번 돌렸을 때 결과가 바뀌는 테스트 | `flaky_runs.py` | FAIL |
| 실행마다 종료 코드가 바뀜 | `flaky_runs.py` | FAIL |
| 테스트별 결과 줄을 못 읽음(종료 코드만 비교) | `flaky_runs.py` | WARN |

- Python(pytest·unittest)과 JS/TS(jest·vitest)를 읽는다.
- `flaky_runs.py`는 pytest면 `-rA`(또는 `-v`), jest·vitest면 verbose 출력이 필요하다. 흔들림의 흔한 원인: 집합·딕셔너리 순서, 현재 시각, 실행 순서에 기대는 전역 상태, 네트워크.
