# anti-ui-slop-pro

웹페이지·랜딩·판매 페이지·앱 화면을 새로 만들거나 다시 디자인할 때, 또는 "AI가 만든 것 같다"는 화면을 고칠 때 사용. Design Contract → 디자인 플랜 → 카피 → 히어로 단독 검토 → 전체 빌드 → 정적 게이트(ui_gate) → 4폭 렌더(render) → 별도 관점 크리틱(최대 3라운드). Taste Skill·Hallmark·refactoring-ui·Impeccable·frontend-design의 규칙을 하나로 합친 버전.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="anti-ui-slop-pro 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** VocalTuner 판매 페이지 첫 화면을 만들어 줘.

### 적용 전: 스킬 없이 만든 페이지

보라 그라데이션, 강조 단어 하나, 이모지 버튼, 지어낸 후기와 별점. 업종 누구나 만드는 기본값이다.

예제: [`examples/before/index.html`](examples/before/index.html)

```console
$ python3 scripts/ui_gate.py examples/before/index.html
[WARN] font-literal: examples/before/index.html:4  font-family outside tokens
[WARN] optical-center: buttons/badges without text-box: trim-both cap alphabetic (render.py measures the real ink offset)
[WARN] spacing-scale: off-scale values ['14px', '28px'] (scale: 4 8 10 12 16 20 24 32 40 48 64 80 96 120 128)
[WARN] spacing-fluid: no clamp() in padding/gap; use clamp(mobile, vw, desktop) instead of per-breakpoint values
[WARN] overflow-clip: html/body should carry overflow-x: clip
[FAIL] default-font: examples/before/index.html:4  font-family starts with inter
[FAIL] overflow-hidden: examples/before/index.html:4  overflow-x: hidden on html/body (use clip)
[FAIL] color-literal: examples/before/index.html:4  background: #0b0b14 (use a :root token)
[FAIL] color-literal: examples/before/index.html:4  color: #fff (use a :root token)
[FAIL] color-literal: examples/before/index.html:6  color: #c4b5fd (use a :root token)
[FAIL] color-literal: examples/before/index.html:7  background: #7c3aed (use a :root token)
[FAIL] violet: examples/before/index.html:7  background: #7c3aed
[FAIL] color-literal: examples/before/index.html:7  background: #3b82f6 (use a :root token)
[FAIL] 100vw: examples/before/index.html:7  width: 100vw
[FAIL] tracked-caps: examples/before/index.html:8  uppercase + letter-spacing
[FAIL] color-literal: examples/before/index.html:8  color: #e9d5ff (use a :root token)
[FAIL] color-literal: examples/before/index.html:10  background: #f0abfc (use a :root token)
[FAIL] violet: examples/before/index.html:10  background: #f0abfc
[FAIL] color-literal: examples/before/index.html:10  background: #22d3ee (use a :root token)
[FAIL] color-literal: examples/before/index.html:11  background: #10b981 (use a :root token)
[FAIL] color-literal: examples/before/index.html:11  color: #fff (use a :root token)
[FAIL] transition-all: examples/before/index.html:11  transition: all .3s
[FAIL] color-literal: examples/before/index.html:13  background: #1e1b4b (use a :root token)
[FAIL] transition-all: examples/before/index.html:13  transition: all .3s
[FAIL] color-literal: examples/before/index.html:14  background: #312e81 (use a :root token)
[FAIL] color-literal: examples/before/index.html:15  color: #fbbf24 (use a :root token)
[FAIL] chrome-emoji: examples/before/index.html:17  🚀 VocalTuner
[FAIL] eyebrow: examples/before/index.html:19  class 'eyebrow'
[FAIL] eyebrow: examples/before/index.html:20  short 'Introducing VocalTuner AI' right above <h1>
[FAIL] one-word-highlight: examples/before/index.html:20  '혁신' in '보컬 보정의 혁신을 경험하세요'
[FAIL] chrome-emoji: examples/before/index.html:22  ✨ 지금 시작하기
[FAIL] nested-card: examples/before/index.html:25  card inside card
[FAIL] nested-card: examples/before/index.html:25  card inside card
[FAIL] nested-card: examples/before/index.html:26  card inside card
[FAIL] invented-proof: examples/before/index.html:26  star rating
[FAIL] nested-card: examples/before/index.html:27  card inside card
[FAIL] email-signup-end: examples/before/index.html:29  email signup at the end of the page
[FAIL] focus-visible: no :focus-visible style for interactive elements
[FAIL] reduced-motion: motion without a prefers-reduced-motion fallback
[FAIL] states: no 'loading' state found (data/form screens need loading, empty, error, success)
[FAIL] states: no 'empty' state found (data/form screens need loading, empty, error, success)
[FAIL] states: no 'error' state found (data/form screens need loading, empty, error, success)
[FAIL] states: no 'success' state found (data/form screens need loading, empty, error, success)
[FAIL] long-values: emails/URLs present but nothing lets long values wrap (overflow-wrap: anywhere)
[FAIL] korean-line-break: Korean text without word-break: keep-all (headings break mid-word)
[FAIL] gradient: examples/before/index.html:7  linear-gradient(135deg, #7c3aed, #3b82f6) (no brand reason)
[FAIL] gradient: examples/before/index.html:10  linear-gradient(90deg, #f0abfc, #22d3ee) (no brand reason)
[FAIL] accents: 7 accent hue families > 1
[FAIL] radius: ['14px', '20px'] not one scale; literal values ['14px', '20px']: use --radius-* tokens
[FAIL] duplicate-label: target '#pricing' has labels ['요금제', '플랜 보기']
[FAIL] inert: examples/before/index.html:17 <a> '🚀 VocalTuner' does nothing (href=#, no handler)
[FAIL] inert: examples/before/index.html:22 <button> '✨ 지금 시작하기' does nothing (href=#, no handler)
카운트 체크                    값    기준            결과
  액센트 색                    7     ≤1              FAIL
  radius 스케일 값             2     ≤3, 한 스케일   FAIL
  UI 크롬 이모지               2     0               FAIL
  브랜드 이유 없는 그라데이션  2     0               FAIL
  같은 의도의 중복 라벨        1     0               FAIL
  inert 컨트롤                 2     0               FAIL
result: FAIL  (47 fail, 5 warn)
```

→ exit **1**

### 적용 후: Contract부터 크리틱까지 거친 페이지

실제 편집 화면을 첫 화면에 두고, 행동은 하나만, 색은 역할 토큰으로, 줄바꿈은 쉼표 단위로.

예제: [`examples/after/index.html`](examples/after/index.html)

```console
$ python3 scripts/ui_gate.py examples/after/index.html
[WARN] spacing-fluid: no clamp() in padding/gap; use clamp(mobile, vw, desktop) instead of per-breakpoint values
카운트 체크                    값    기준            결과
  액센트 색                    1     ≤1              ok
  radius 스케일 값             2     ≤3, 한 스케일   ok
  UI 크롬 이모지               0     0               ok
  브랜드 이유 없는 그라데이션  0     0               ok
  같은 의도의 중복 라벨        0     0               ok
  inert 컨트롤                 0     0               ok
result: PASS  (0 fail, 1 warn)
```

→ exit **0**

```console
$ python3 scripts/render.py examples/after/index.html --out examples/after/shots
color-area @1440: base 79.4% / secondary 20.2% / accent 0.4% (aim 60/30/10)
shots: examples/after/shots/  result: PASS (0 fail)
```

→ exit **0**

```console
$ python3 scripts/widgets.py examples/widgets/after.html
found: dialogs 1  menus 1  tips 1  carousels 1  sortables 3  commands 1  charts 1  toasts 1  icons 2  axe ran
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 지어낸 후기·별점·'10배' 같은 수치가 사라지고, 실제 편집 화면이 첫 화면에 들어갔다.
- 액센트 색 4개에서 1개로, radius 3종에서 토큰 2개로 줄었다.
- 4개 폭에서 넘침, 줄바꿈 위치, 버튼 글자 가운데, 대비, 여백을 실제 렌더로 확인했다.
- 움직이는 부품(대화상자, 메뉴, 툴팁, 토스트, 캐러셀, 정렬 목록, 명령 팔레트, 차트, 아이콘 버튼)을 widgets.py가 키보드로 조작하고 axe-core로 확인한다. 같은 부품을 망가뜨린 examples/widgets/before.html은 22건 FAIL이다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/ui/anti-ui-slop-pro
python3 scripts/ui_gate.py examples/before/index.html
python3 scripts/ui_gate.py examples/after/index.html
python3 scripts/render.py examples/after/index.html --out examples/after/shots
python3 scripts/widgets.py examples/widgets/after.html
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill anti-ui-slop-pro
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`anti-ui-slop-pro/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `NOTICE.md`
- `SKILL.md`
- `assets/`
- `docs/`
- `examples/`
- `licenses/`
- `references/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py anti-ui-slop-pro</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
