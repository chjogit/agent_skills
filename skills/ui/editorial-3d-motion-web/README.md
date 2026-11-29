# editorial-3d-motion-web

스크롤에 따라 움직이는 3D 배경, 모션이 많은 랜딩·포트폴리오·에디토리얼 페이지를 만들 때 사용 ("애니메이션 사이트 만들어줘", "스크롤 3D 배경 웹페이지", "인터랙티브 랜딩페이지"). 8px 격자, 역할별 OKLCH 색 토큰과 실시간 대비, --motion-scale 하나로 늦추고 끄는 모션, 라이브러리 없는 Canvas 2D 3D 엔진을 시작 템플릿에서 출발해 만들고, motion_lint.py와 motion_probe.py로 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="editorial-3d-motion-web 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 스크롤하면 3D 배경이 움직이는 인터랙티브 랜딩 페이지를 만들어 줘.

### 적용 전: 흔한 방식으로 만든 페이지

보라 그라데이션과 파티클 배경. 매 프레임 스타일을 읽고, setInterval로 left를 바꾸고, transition: all을 쓴다. 감속 설정이 없고 속도도 끌 수 없다.

예제: [`examples/before/index.html`](examples/before/index.html)

```console
$ python3 scripts/motion_lint.py examples/before/index.html
[WARN] examples/before/index.html: hidden-pause: rAF loop never pauses when the tab is hidden
[WARN] examples/before/index.html: scroll-reads: scroll listener without { passive: true }
[WARN] examples/before/index.html: scroll-reads: layout read inside the scroll handler; store scrollY and do the work in rAF
[WARN] examples/before/index.html: resize: canvas is never re-measured on resize
[WARN] examples/before/index.html: 3d-toggle: no 3D on/off control (data-3d-toggle) for low-power devices or preference
[WARN] examples/before/index.html: motion-control: no visible motion control (1x / 0.5x / off)
[WARN] examples/before/index.html: telemetry: no window.__motion telemetry
[FAIL] examples/before/index.html: transition-all: 'all .4s' animates every property; name transform/opacity
[FAIL] examples/before/index.html: transition-all: 'all .5s ease' animates every property; name transform/opacity
[FAIL] examples/before/index.html: transition-all: 'all 1s' animates every property; name transform/opacity
[FAIL] examples/before/index.html: layout-anim: JS writes left/top/width/height every frame; write transform instead
[FAIL] examples/before/index.html: reduced-motion: no prefers-reduced-motion handling (CSS @media or matchMedia)
[FAIL] examples/before/index.html: motion-scale: no --motion-scale token: durations cannot be slowed for inspection or turned off
[FAIL] examples/before/index.html: frame-reads: ['getComputedStyle'] inside the animation frame: read layout/styles once (resize, theme change) and cache
[FAIL] examples/before/index.html: canvas-a11y: background canvas needs aria-hidden="true" (screen readers should skip decoration)
[FAIL] examples/before/index.html: canvas-a11y: background canvas without pointer-events: none (it would swallow clicks)
[FAIL] examples/before/index.html: canvas-dpr: canvas size ignores devicePixelRatio; lines blur on high-DPI screens
result: FAIL (10 fail, 7 warn)
```

→ exit **1**

```console
$ python3 scripts/motion_probe.py examples/before/index.html --out examples/probe-before
desktop: frame median 16.6 ms, p95 19.5 ms, CLS 0.089, long tasks 0
contrast theme default: 4 below threshold
phone: frame median 16.7 ms, p95 17.1 ms, CLS 0.127, long tasks 0
[WARN] layout-shift: desktop CLS 0.089
[WARN] progress: no [data-progress] bar
[WARN] motion-control: no [data-motion-option] buttons
[WARN] 3d-toggle: no [data-3d-toggle] control
[WARN] contrast: theme default: gradient-clipped text cannot be measured, check by eye: ['미래']
[WARN] telemetry: no window.__motion (running/segments/scene); hidden-pause and density checks skipped
[FAIL] stuck-reveal: desktop 1 block(s) still invisible after scrolling past: ['지금 바로 시작하세요.© Motion Studio']
[FAIL] contrast: theme default: '차원이 다른 인터랙티브 경험' 3.84:1 < 4.5 (over the 3D layer: put a surface behind it)
[FAIL] contrast: theme default: '60fps 애니메이션' 3.54:1 < 4.5 (over the 3D layer: put a surface behind it)
[FAIL] contrast: theme default: '놀라운 디자인' 3.54:1 < 4.5 (over the 3D layer: put a surface behind it)
[FAIL] contrast: theme default: '무한한 가능성' 3.54:1 < 4.5 (over the 3D layer: put a surface behind it)
[FAIL] layout-shift: phone CLS 0.127
[FAIL] stuck-reveal: phone 1 block(s) still invisible after scrolling past: ['지금 바로 시작하세요.© Motion Studio']
[FAIL] reduced-motion: content still animating in 120 ms after scrolling: ['⚡ 빠른60fps 애니메이션', '🎨 아름다운놀라운 디자인']
[FAIL] reduced-motion: the 3D background keeps moving on its own
screens: examples/probe-before/  result: FAIL (9 fail, 6 warn)
```

→ exit **1**

### 적용 후: 시작 템플릿에서 만든 페이지

8px 격자의 비대칭 편집 구성, 역할별 색과 실시간 대비, 1x·0.5x·끔 모션 제어, 섹션을 따라가는 Canvas 3D 장면. 코드보다 MOTION-SPEC.md를 먼저 썼다.

예제: [`examples/after/index.html`](examples/after/index.html), [`examples/after/MOTION-SPEC.md`](examples/after/MOTION-SPEC.md)

```console
$ python3 scripts/motion_lint.py examples/after/index.html
result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/motion_probe.py examples/after/index.html --out examples/probe-after
desktop: frame median 16.6 ms, p95 17.3 ms, CLS 0.000, long tasks 0
motion-scale per option: {'normal': '1', 'slow': '2', 'off': '0'}
contrast theme navy: 0 below threshold
contrast theme stone: 0 below threshold
contrast theme studio: 0 below threshold
phone: frame median 16.7 ms, p95 17.0 ms, CLS 0.000, long tasks 0
3D segments at top: desktop 134, phone 46
screens: examples/probe-after/  result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 정적 검사 FAIL 10건이 0건이 되었다: 레이아웃 속성 애니메이션, 매 프레임 스타일 읽기, DPR 무시, 감속 설정 없음 등.
- 실제 렌더 검사에서 끝까지 안 보이던 푸터, 배너가 끼어들며 생긴 레이아웃 밀림(폰에서 CLS 기준 0.1 초과), 3D 위 흐린 글자(4.5:1 미달)가 사라졌다.
- 감속 설정에서 배경이 멈추고 내용이 바로 보인다. 탭이 가려지면 루프가 멈춘다.
- 테마 3종 모두 대비 기준을 통과한다. 폰에서는 3D 선을 데스크톱의 약 3분의 1만 그린다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/ui/editorial-3d-motion-web
python3 scripts/motion_lint.py examples/before/index.html
python3 scripts/motion_probe.py examples/before/index.html --out examples/probe-before
python3 scripts/motion_lint.py examples/after/index.html
python3 scripts/motion_probe.py examples/after/index.html --out examples/probe-after
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill editorial-3d-motion-web
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`editorial-3d-motion-web/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `assets/`
- `docs/`
- `examples/`
- `references/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py editorial-3d-motion-web</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
