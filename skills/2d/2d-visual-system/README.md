# 2d-visual-system

Consistent 2D illustration, icons, and visual language. Enforce style consistency and purposeful use of visual elements.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="2d-visual-system 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 플레이어 화면 아이콘 4개(재생, 폴더, 마이크, 설정)를 그려 줘.

### 적용 전: 아이콘마다 다른 규칙

채움과 선, 1px과 6px 두께, 각진 모서리와 둥근 모서리, 4가지 색과 그라데이션이 한 줄에 섞였다.

예제: [`examples/before/icons.svg`](examples/before/icons.svg)

### 적용 후: 한 가지 시각 언어

24 단위 격자, 선 2px, 둥근 끝과 이음, 색은 본문색 하나. 아이콘은 꾸밈이 아니라 뜻을 전한다.

예제: [`examples/after/icons.svg`](examples/after/icons.svg)

### 달라진 점

- 선 두께 3종에서 1종으로, 색 5개(그라데이션 포함)에서 1개로 줄었다.
- 모든 아이콘이 같은 크기 상자 안에서 같은 무게로 보인다.
- 이 스킬은 판단 원칙이라 검사 코드가 없다. 웹에 쓰면 색과 개수는 anti-ui-slop-pro의 ui_gate.py가 잡는다.

## 설치

```bash
npx skills add chjogit/agent_skills --skill 2d-visual-system
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`2d-visual-system/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py 2d-visual-system</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
