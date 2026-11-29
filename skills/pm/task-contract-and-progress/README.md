# task-contract-and-progress

비자명한 작업을 시작·재개·인계할 때 작업 계약을 쓰고 progress.md를 갱신한다. Use at the start of any non-trivial task, and when resuming or handing off multi-step work in any project.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="task-contract-and-progress 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 판매 페이지 좀 더 좋게 만들어 줘. (여러 단계짜리 작업)

### 적용 전: 목표가 흐린 진행 기록

무엇을 내면 끝인지, 무엇을 바꾸면 안 되는지 없다. '보기 좋아지면'은 확인할 수 없다.

예제: [`examples/before/progress.md`](examples/before/progress.md)

```console
$ python3 scripts/progress.py check --file examples/before/progress.md
[WARN] contract has no '- 고정할 것:' line (separate what stays fixed from what may change)
[WARN] contract has no '- 변수로 둘 것:' line (separate what stays fixed from what may change)
done-when: 0/1 checked
[FAIL] contract 'Deliverable' is empty
[FAIL] 'Done when' not verifiable (add a command, number or file): - [ ] 보기 좋아지면
[FAIL] '다음 행동' is empty
result: FAIL
```

→ exit **1**

### 적용 후: 계약을 먼저 쓴 진행 기록

목표, 제약, 산출물, 고정할 것과 변수로 둘 것, 명령으로 확인할 수 있는 완료 조건, 다음 행동.

예제: [`examples/after/progress.md`](examples/after/progress.md)

```console
$ python3 scripts/progress.py check --file examples/after/progress.md
done-when: 1/3 checked
result: PASS
```

→ exit **0**

### 달라진 점

- 완료 조건이 '보기 좋아지면'에서 실행할 명령과 exit 0으로 바뀌었다.
- 고정할 것(주요 행동, 색 역할, 대비)과 변수(색 값, 서체)를 나눠 수정 범위가 분명하다.
- 중단해도 다음 사람이 '현재 단계'와 '다음 행동'부터 이어 간다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/pm/task-contract-and-progress
python3 scripts/progress.py check --file examples/before/progress.md
python3 scripts/progress.py check --file examples/after/progress.md
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill task-contract-and-progress
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`task-contract-and-progress/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py task-contract-and-progress</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
