# product-clarity

Clear product requirements and scope control. Force explicit success criteria and cut scope ruthlessly.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="product-clarity 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** VocalTuner 사용자용 웹 화면 기획을 정리해 줘.

### 적용 전: 하고 싶은 것을 다 적은 기획

기능 7개, 성공 기준 없음, 하지 않을 것 없음. '빨리, 완성도 높게'는 확인할 수 없다.

예제: [`examples/before/spec.md`](examples/before/spec.md)

### 적용 후: 작고 끝낼 수 있는 기획

성공 지표 하나, 하는 것 두 개, 이번에 하지 않는 것 목록, 구현 전에 정한 완료 조건.

예제: [`examples/after/spec.md`](examples/after/spec.md)

### 달라진 점

- 범위를 '대시보드 전체'에서 '라이선스 조회와 PC 해제'로 줄였다.
- 성공을 숫자 하나(인증 문의 주 12건 → 4건 이하)로 판단한다.
- 빠진 기능은 '하지 않는 것'에 적어 범위가 다시 늘어나는 것을 막는다.
- 이 스킬은 판단 원칙이라 검사 코드가 없다. 완료 조건 형식 검사는 task-contract-and-progress가 한다.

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

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py product-clarity</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
