---
name: robust-testing
description: Behavior-focused testing. Write tests that protect user-visible behavior and fail clearly. Avoid brittle implementation tests.
license: MIT
---

# Robust Testing

## Principles
- Test user-visible behavior.
- Arrange-Act-Assert clearly.
- Failures should explain what broke and why.
- Prefer integration over unit when the cost is similar.
- No tests that only check that a function was called.

## 실행할 코드
경로는 이 스킬 폴더 기준이다. 테스트를 쓰거나 고친 뒤 실행한다.

```bash
python scripts/brittle_tests.py <tests_dir> [...]
```
- Python(pytest·unittest)과 JS/TS(jest·vitest) 테스트에서 assertion이 없는 테스트, 호출 여부만 확인하는 테스트(`assert_called*`, `toHaveBeenCalled*`), 비공개 멤버 검사, 스냅샷만 있는 테스트, 실제 sleep·타이머를 쓰는 테스트를 찾는다.
- 찾은 테스트는 사용자에게 보이는 결과를 검사하도록 고친다. 호출 확인은 외부 시스템 경계(결제, 메일 발송)에서만 결과 검사와 함께 쓴다.
