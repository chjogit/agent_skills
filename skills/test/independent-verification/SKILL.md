---
name: independent-verification
description: 완료 보고 전에 결정적 검사, 독립 측정, A/B 비교, 자기 작업 반박 검토를 한다. Use before reporting any work as done.
license: MIT
---

# Independent Verification

- 검증(테스트, ./check.sh, 타입체크, 린트 등)을 실행하고 출력 증거를 붙이기 전에는 완료로 표시하지 않는다.
- 빌더에서 검증자로 관점을 바꿔 거절할 이유를 찾는다.
- 주관적 판단보다 결정적 검사를 우선한다.
- 순환 측정 금지: 알고리즘이 쓴 값으로 자기 결과를 채점하지 않고, 독립된 방법이나 원본 대비로 잰다.
- 같은 입력으로 기준선과 비교(전/후, A/B)하고 차이를 보고한다.
- 고치려던 종류의 결함이 새로 생기지 않았는지(회귀) 확인한다.
- 사람이 판단할 결과(소리, 화면)는 수치와 샘플 파일을 주고 최종 판정은 사용자에게 맡긴다.
- UI는 AI 티 나는 디자인 패턴 제거, 접근성, 반응형을 함께 확인한다.
- 보고에는 실행한 것, 출력, 검증하지 못한 것, 열린 위험을 적는다.

## 실행할 코드
경로는 이 스킬 폴더 기준이다.

```bash
python scripts/verify.py run --cwd <project>                    # 검사 자동 탐지 후 실행, verification.md 작성
python scripts/verify.py run --cmd "pytest -q" --cmd "npm run build"   # 검사를 직접 지정
python scripts/verify.py ab before.json after.json --lower error_cents --lower latency_ms --tol 0.02
```
- `run`: check.sh, npm(typecheck·lint·test·build), pytest·ruff·mypy를 찾아 실행하고, 명령마다 exit 코드와 출력 끝 15줄을 verification.md에 남긴다. 보고서의 "반박 검토 / 회귀 확인 / 검증하지 못한 것 / 열린 위험"을 채운 뒤에 완료를 보고한다.
- `ab`: 같은 입력으로 잰 전/후 수치 JSON을 비교한다. 작을수록 좋은 지표는 `--lower`로 지정한다. 기준보다 나빠진 지표가 있으면 exit 1이다. 수치는 결과를 만든 알고리즘이 아닌 독립된 측정 도구로 뽑는다.
- 다른 스킬의 검사 스크립트(ui_gate, loudness, check_video 등)는 `--cmd`로 함께 넣는다.
