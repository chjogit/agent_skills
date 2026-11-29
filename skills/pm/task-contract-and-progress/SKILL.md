---
name: task-contract-and-progress
description: 비자명한 작업을 시작·재개·인계할 때 작업 계약을 쓰고 progress.md를 갱신한다. Use at the start of any non-trivial task, and when resuming or handing off multi-step work in any project.
license: MIT
---

# Task Contract & Progress

## 시작 전: 작업 계약
- Goal / Constraints / Deliverable
- **고정할 것 / 변수로 둘 것**: 바꾸면 결과의 의미가 달라지는 것(원칙, 역할, 경계, 인터페이스, 평가 기준)과 갈아 끼워도 되는 것(색 값, 모듈 구현, 라이브러리, 파라미터)을 나눈다. 고정한 것은 바꾸기 전에 묻고, 변수는 근거만 남기고 바꾼다.
- Done when (검증 가능해야 함)
- 막히면: 멈추고 STATE.md 또는 progress.md에 기록

## 작업 중
progress.md에 현재 단계, 결정과 이유, 산출물, 열린 위험, 다음 행동을 유지한다.

## 중단 규칙
- 같은 오류가 두 번 나오면 멈추고 시도한 것을 보고한다.
- 같은 실패 접근은 최대 3회까지만 재시도한다.
- 철회한 접근은 이유와 함께 기록해 반복하지 않는다.

## 재개·인계
progress.md를 먼저 읽는다. 인계 시 상세는 별도 문서로 가리키고, 루트 CLAUDE.md는 40줄 안팎의 지도로 짧게 유지한다.

## 실행할 코드
경로는 이 스킬 폴더 기준이다.

```bash
python scripts/progress.py init --goal "<목표>"          # 계약 뼈대 생성 (이미 있으면 거부 → 먼저 읽기)
python scripts/progress.py check                        # 계약·완료 조건·다음 행동·CLAUDE.md 길이 검사
python scripts/progress.py attempt "<오류 메시지 또는 접근>"  # 실패 기록. exit 1이면 멈추고 보고
python scripts/progress.py drop "<접근>" "<철회 이유>"     # 철회한 접근 기록
```
- 시작할 때 `init` 후 계약을 채우고 `check`가 PASS할 때까지 고친다. "Done when"에는 실행할 명령, 수치, 파일 중 하나가 있어야 통과한다. "고정할 것 / 변수로 둘 것"이 비어 있어도 FAIL이다(예전 양식이라 줄 자체가 없으면 WARN).
- 실패할 때마다 `attempt`로 기록한다. 숫자·경로·따옴표 안 값을 지운 오류 모양으로 같은 실패를 묶어서, 두 번째부터 STOP을 낸다. STOP이면 재시도하지 말고 시도한 것을 보고한다.
- 작업을 마치거나 인계하기 전에 `check`를 한 번 더 돌린다.
