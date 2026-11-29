# ux-intent-first

User-intent-first UX design. Focus on jobs-to-be-done, clear flows, and accessibility without adding unnecessary complexity.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="ux-intent-first 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 플러그인 설치 문의 폼을 만들어 줘.

### 적용 전: 기능부터 나열한 폼

받을 수 있는 정보를 다 묻는다. 라벨 대신 흐린 placeholder, 동의는 한 칸에 묶고, 보낸 뒤 무슨 일이 생기는지 말하지 않는다.

예제: [`examples/before/index.html`](examples/before/index.html)

### 적용 후: 사용자의 일에서 시작한 폼

할 일은 '설치 문제를 알리고 답을 받는다' 하나. 필요한 칸 두 개, 보이는 라벨, 도움말, 보낸 뒤의 상태를 둔다.

예제: [`examples/after/index.html`](examples/after/index.html)

### 달라진 점

- 입력 칸 11개에서 2개로: 답장에 꼭 필요한 것만 묻는다.
- placeholder 라벨을 보이는 라벨과 도움말로 바꿨다. 글자 대비도 4.5:1 이상이다.
- 보낸 뒤 결과(접수 번호)를 같은 자리에 알려 준다.
- 이 스킬은 판단 원칙이라 검사 코드가 없다. 화면 검사는 anti-ui-slop-pro의 render.py로 한다.

## 설치

```bash
npx skills add chjogit/agent_skills --skill ux-intent-first
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`ux-intent-first/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py ux-intent-first</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
