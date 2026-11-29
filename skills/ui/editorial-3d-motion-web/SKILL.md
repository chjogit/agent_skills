---
name: editorial-3d-motion-web
description: 스크롤에 따라 움직이는 3D 배경, 모션이 많은 랜딩·포트폴리오·에디토리얼 페이지를 만들 때 사용 ("애니메이션 사이트 만들어줘", "스크롤 3D 배경 웹페이지", "인터랙티브 랜딩페이지"). 8px 격자, 역할별 OKLCH 색 토큰과 실시간 대비, --motion-scale 하나로 늦추고 끄는 모션, 라이브러리 없는 Canvas 2D 3D 엔진을 시작 템플릿에서 출발해 만들고, motion_lint.py와 motion_probe.py로 검사한다.
license: MIT
---

# Editorial 3D Motion Web

스크롤과 공간감이 있는 웹페이지를 **설명할 수 있게** 만든다.
움직임마다 이유가 있고, 속도를 늦추거나 끌 수 있고, 3D 배경은 글을 방해하지 않으며, 60fps를 지킨다.

**고정할 것**: 역할 이름(색·간격·모션 토큰), 8px 단계, `--motion-scale` 규칙, 대비 기준(4.5:1 / 3:1), 프레임 예산, 장면과 섹션의 대응.
**변수로 둘 것**: 원시 색 값, 서체, 장면의 모양(격자·리본·면·고리), 카메라 위치, 지속 시간 값.

## 0. 쓰기 전에: 모션과 3D가 필요한가

움직임 하나는 네 가지 중 하나를 말해야 한다. 말하지 않으면 뺀다.

| 이유 | 예 |
|---|---|
| **위치**: 지금 어디에 있나 | 스크롤 진행 바, 섹션마다 바뀌는 3D 장면 |
| **관계**: 무엇과 무엇이 연결되나 | 왼쪽 단계와 오른쪽 상태가 같이 바뀌는 스티키 구간 |
| **상태**: 무엇이 바뀌었나 | 버튼 눌림, 테마 전환, 활성 단계 강조 |
| **주목**: 어디를 먼저 보나 | 첫 화면 제목의 줄 단위 등장(한 번만) |

- 폼, 문서, 데이터 표처럼 읽고 입력하는 화면에는 이 스킬을 쓰지 않는다. `anti-ui-slop-pro`만으로 충분하다.
- 화면 설계 전체(Design Contract, 카피, 히어로, 크리틱)는 `anti-ui-slop-pro`가 설치돼 있으면 그 절차를 먼저 따르고, 이 스킬은 모션·3D·테마 층을 더한다.

## 1. 절차

1. **계약**: 목표, 주요 행동 하나, 고정할 것 / 변수로 둘 것을 적는다.
2. **모션 명세**: `references/motion-spec-template.md`를 복사해 `MOTION-SPEC.md`를 쓴다. 요청 원문, 섹션마다 3D 장면, 움직이는 요소마다 이유·속성·토큰·꺼졌을 때의 모습, **의도한 연출**(잠깐 이상해 보여도 되는 것과 그 시간). **코드보다 먼저.**
3. **템플릿에서 시작**: `assets/starter/index.html`을 복사한다. 엔진, 모션 제어, 테마, 대비 패널, 텔레메트리가 이미 검사를 통과한 상태다. 내용과 장면만 바꾼다. 처음부터 다시 짜지 않는다.
4. **레이아웃 → 색 → 모션 → 3D** 순서로 고친다(아래 2~5절). 순서를 지키면 3D를 끈 상태에서도 페이지가 완성돼 있다.
5. **검사**: `motion_lint.py`(정적) → `motion_probe.py`(실제 렌더). `anti-ui-slop-pro`가 있으면 `ui_gate.py`, `render.py`도 돌린다.
6. **의도 이탈 제거**: 7절. 검사가 통과해도 사람이 받는 결과물이 명세와 다르면 고친다.
7. **보고**: 9절의 항목을 붙인다.

```bash
cp -r assets/starter ./site            # 시작
python scripts/motion_lint.py site/index.html
python scripts/motion_probe.py site/index.html --out site/probe
```

## 2. 레이아웃: 8px 격자와 비대칭 편집 구성

| 역할 | 값 | 토큰 |
|---|---|---|
| 기본 단위 | 8px (미세 보정만 4px) | `--s1`=8 … `--s15`=120 |
| 페이지 좌우 여백 | 16 → 32px | `--gutter: clamp(16px, 4vw, 32px)` |
| 섹션 사이 | 64 → 120px | `--section-gap: clamp(64px, 10vw, 120px)` |
| 카드·패널 안쪽 | 20 → 32px | `--card-pad: clamp(20px, 3vw, 32px)` |
| 제목 ↔ 본문 | 8 → 16px | `--title-gap: clamp(8px, 1vw, 16px)` |
| 관련 요소 사이 | 8 → 16px | `--s1`, `--s2` |

- 간격은 부모의 `gap`으로 준다. 자식 `margin`은 쓰지 않는다.
- 12열 격자에서 **비대칭**으로 놓는다: 번호·라벨 2열, 본문 7열, 보조 3열처럼. 같은 카드 3개를 나란히 놓는 구성은 기본값이라 피한다.
- 구분은 1px 헤어라인(`--border`)으로. 그림자와 둥근 카드를 겹겹이 쌓지 않는다.
- 제목은 문장·쉼표 단위로 줄을 나눈다(`.line`, `.clause`). 본문은 `word-break: keep-all`.

## 3. 색: 역할 토큰, 테마, 실시간 대비

- **두 단**: 원시 토큰(`--navy-29`, OKLCH)은 `:root`에만, 컴포넌트는 역할 토큰만 쓴다.
  역할: `--bg`, `--surface`, `--text-primary`, `--text-muted`, `--border`, `--accent`, `--accent-contrast`, `--line`(3D 선).
- **테마**는 `[data-theme]`에서 역할 → 원시 연결만 바꾼다. 기본 3종과 실측 대비는 `references/themes.md`.
- **강조색 고르기**: `<input type="color">`로 `--accent-user`를 덮어쓴다. 바꿀 때마다 네 가지 대비를 계산해 보여 준다(본문/바탕 4.5, 보조/패널 4.5, 버튼 글자/강조 4.5, 강조/바탕 3).
  미달이면 "대비 맞추기"가 색상(H)과 채도(C)는 두고 명도(L)만 찾아 기준을 맞춘다.
- **Canvas와 동기화**: 테마가 바뀔 때만 `getComputedStyle`로 `--line`, `--accent`를 읽어 RGB로 바꿔 엔진에 넘긴다. 매 프레임 읽지 않는다.
- **3D 위의 글자**: 선 투명도는 0.08~0.25. 글이 길게 이어지는 블록은 `--surface` 패널 위에 둔다. 그라데이션으로 칠한 글자는 대비를 잴 수 없으니 쓰지 않는다.

## 4. 모션: 한 값으로 늦추고 끈다

### 토큰 (`references/motion-system.md`에 전체 표)

| 토큰 | 기준값 | 쓰는 곳 |
|---|---|---|
| `--dur-1` | 120ms | 눌림, 호버 색 |
| `--dur-2` | 240ms | 작은 이동(자석 버튼), 토글 |
| `--dur-3` | 480ms | 패널 전환, 교차 페이드 |
| `--dur-4` | 800ms | 등장(줄 단위 리빌) |
| `--stagger` | 70ms | 줄 사이 지연 |
| `--ease-out` / `--ease-in-out` / `--ease-in` | 도착 / 이동 / 퇴장 | |

- 모든 시간은 `calc(<ms> * var(--motion-scale))`. JS의 시간(Web Animations duration, 3D의 시간 흐름과 감쇠)도 같은 값을 쓴다.
- `--motion-scale`: **1** 보통, **2** 절반 속도(타이밍 점검용), **0** 끔.
- 머리글에 **1x / 0.5x / 끔** 버튼(`data-motion-option`)을 항상 보이게 둔다. 고른 값은 저장한다(try/catch).
- `prefers-reduced-motion: reduce`이면 처음부터 끔. 사용자가 직접 고른 값이 있으면 그 값을 따른다.

### 움직이는 것과 꺼졌을 때

| 요소 | 속성 | 트리거 | 끔(0)일 때 |
|---|---|---|---|
| 스크롤 진행 바 | `transform: scaleX()` | 스크롤 | 그대로(위치 정보라 유지) |
| 줄 단위 리빌 | `transform`, `opacity` | 화면에 들어올 때 한 번 | 바로 보임 |
| 자석 버튼 | `transform: translate()` ±6px | 정밀 포인터 호버 | 꺼짐 |
| 스티키 단계 | `opacity`, `transform`, 3D 층 강조 | 단계가 화면 가운데 | 바로 전환 |
| 이징 비교 데모 | Web Animations `transform` | 버튼 | 바로 이동 |
| 3D 카메라 | Canvas | 스크롤 | 감쇠 없이 장면 자세로 바로, 시간 흐름 멈춤, 요청이 있을 때만 그림 |

- **움직이는 속성은 `transform`과 `opacity`만.** `width`, `height`, `top`, `left`, `margin`, `padding`은 애니메이션하지 않는다. `transition: all` 금지.
- 등장은 한 번만, 한 화면에 하나의 주된 움직임만. 줄 리빌의 전체 지연은 600ms를 넘기지 않는다.
- 퇴장은 등장보다 짧게(약 0.7배), `--ease-in`.
- 스크롤에 **연결된** 움직임(진행 바, 카메라)과 스크롤로 **시작되는** 움직임(리빌)을 구분한다. 연결된 움직임은 rAF에서 `scrollY`만 읽어 계산한다.
- 내용은 JS 없이도 보인다: 숨김 상태는 `.js` 클래스가 있을 때만 건다.

## 5. 3D 배경 엔진 (Canvas 2D, 라이브러리 없음)

전체 수학과 확장 방법은 `references/canvas-3d-engine.md`. 핵심만:

- **장면은 섹션에서 나온다**: 섹션에 `data-scene="grid|wave|planes|rings"`를 단다. 엔진이 크기를 잴 때(리사이즈 때만) 각 섹션의 스크롤 구간을 계산하고, smoothstep으로 교차 페이드한다. 고정 퍼센트(0~25%…)를 하드코딩하지 않는다. 내용 길이가 바뀌어도 장면이 글을 따라간다.

| 기본 장면 | 모양 | 카메라 | 어울리는 섹션 |
|---|---|---|---|
| `grid` | 지평선 격자 + 떠 있는 팔면체 2개 | 눈높이, 살짝 올려 봄 | 첫 화면, 소개 |
| `wave` | Z축으로 늘어선 리본 | 앞으로 다가감, 살짝 회전 | 과정, 흐름 설명 |
| `planes` | 4장의 층, 활성 단계만 강조색으로 들림 | 위에서 비스듬히 | 스티키 단계 |
| `rings` | 천천히 도는 고리 3개 | 뒤로 물러남 | 마무리, 푸터 |

- **카메라**: `{x, y, z, pitch, yaw, fov}`. 카메라 공간으로 옮기고(yaw → pitch), 원근 투영 `x' = x·f / z`.
  **근평면(z = 0.1)에서 선을 잘라** 카메라 뒤의 점이 화면을 가로지르지 않게 한다.
- **부드럽게**: `k = 1 − exp(−dt · 4.5 / motionScale)`로 감쇠한다. 프레임레이트가 달라도 같은 속도다(`current += (target − current) · 0.1` 같은 고정 계수는 120Hz 화면에서 두 배 빨라진다).
- **그리기**: 선을 깊이에 따라 4단계 투명도로 묶어 장면마다 `stroke()` 4번만 부른다.
- **선명도**: `dpr = min(devicePixelRatio, 2)`로 캔버스 크기를 잡고 `setTransform(dpr…)`.
- **예산**: 데스크톱 선 1,500개 이하, 768px 미만 400개 이하(밀도 3단계로 미리 만든다). 22ms 넘는 프레임이 90번 이어지면 밀도를 한 단계 내린다.
- **멈춤**: 탭이 가려지면(`visibilitychange`), 3D를 끄면, 모션을 끄면 연속 루프를 멈추고 요청이 있을 때만 그린다.
- **텔레메트리**: `window.__motion = {scene, t, cam, segments, fps, density, motionScale, threeD, running, drawCount}`. HUD와 `motion_probe.py`가 읽는다. HUD는 250ms마다 한 번만 갱신한다.
- **접근성**: `<canvas aria-hidden="true">`, `pointer-events: none`, `z-index: 0`. 3D 켬/끔 버튼(`data-3d-toggle`)을 둔다.

## 6. 흔한 실수

| 실수 | 대신 |
|---|---|
| 스크롤 핸들러에서 `getBoundingClientRect()` | 핸들러는 `scrollY`만 저장, 계산은 rAF, 위치는 리사이즈 때 재서 캐시 |
| 매 프레임 `getComputedStyle()` | 테마 변경 때 한 번 읽어 RGB로 보관 |
| `setInterval`로 애니메이션 | `requestAnimationFrame` + `dt` |
| 고정 감쇠 계수 | `1 − exp(−dt·rate)` |
| 근평면 처리 없음 | 선분을 z = 0.1에서 자른다 |
| 3배 DPR 그대로 | 2로 제한 |
| 리빌이 끝까지 안 풀림(임계값이 화면 절반 등) | IntersectionObserver, `rootMargin` 하단 −8% 정도, 끔이면 즉시 모두 표시 |
| 늦게 끼어드는 배너로 레이아웃 밀림 | 자리를 미리 잡거나 겹쳐 띄움(CLS 0.1 미만) |
| 글자가 3D 선 위에서 흐림 | `--surface` 패널, 선 투명도 0.25 이하 |
| 보라 그라데이션, 이모지 버튼, 대칭 카드 3개 | 테마 토큰, 하나의 주요 행동, 비대칭 편집 구성 |

## 7. 의도 이탈 제거

의도를 파악하는 것으로 끝나지 않는다. **의도에서 벗어난 것을 없애는 데까지**가 이 스킬의 일이다. 모션 페이지는 "시간"이 있어서 이탈이 특히 잘 숨는다.

- **받는 그대로 본다**: 페이지(데스크톱·폰, 1x·끔), 스크린샷, README 그림, 녹화를 사람이 볼 시점의 상태로 연다. 캡처는 등장 애니메이션이 끝난 뒤에 한다(`motion_probe.py`는 자동).
- **명세와 대조한다**: 보이는 것 중 `MOTION-SPEC.md`의 장면·움직임·의도한 연출에 없는 것이 이탈이다.

| 자주 숨는 이탈 | 잡는 방법 |
|---|---|
| 등장 중간에 찍힌 그림(글자 아래가 잘린 채) | 캡처 전 애니메이션 완료 대기, `slow-settle` |
| 다 끝난 뒤에도 잘린 글자(`overflow: clip` + 좁은 줄 높이) | `clipped-text`: 자르기를 끈 화면과 픽셀 비교 |
| 끝까지 안 풀리는 리빌 | `stuck-reveal` |
| 3D 선이 글자를 덮음 | 테마별 `contrast` |
| 감속 설정에서 남는 움직임 | `reduced-motion` |
| 요청하지 않은 효과(파티클, 커서 트레일, 효과음) | 명세의 움직임 목록에 없는 것을 지운다 |

- 항목마다 `→ 없앰` 또는 `→ 명세에 추가: 이유`. 사람이 먼저 찾아낸 이탈이면 그 종류를 잡는 검사를 `motion_probe.py`에 더하고 다시 돌린다.
- 기록은 `independent-verification`의 `verify.py run --intent "<요청 원문>"` → `verify.py check`. 없으면 `MOTION-SPEC.md` 끝의 '의도 이탈' 칸.

## 8. 검사

```bash
python scripts/motion_lint.py <index.html | 폴더>
python scripts/motion_probe.py <index.html | URL> [--out probe/] [--strict]
```

| 항목 | 도구 | 판정 |
|---|---|---|
| 레이아웃 속성 애니메이션, `transition: all` | lint | FAIL |
| `prefers-reduced-motion` 처리 없음 | lint | FAIL |
| `--motion-scale` 없음, 또는 이를 거치지 않는 지속 시간 | lint | FAIL |
| 애니메이션 프레임 안에서 레이아웃·스타일 읽기 | lint | FAIL |
| 캔버스 `aria-hidden`·`pointer-events: none` 없음, DPR 무시 | lint | FAIL |
| `setInterval` 애니메이션 | lint | FAIL |
| 스크롤 핸들러의 읽기·passive 없음, DPR 상한·숨김 정지·리사이즈·모션 제어·3D 토글·텔레메트리 없음 | lint | WARN |
| 스크롤 중 p95 프레임 간격 50ms 초과(25ms 초과 WARN) | probe | FAIL |
| CLS 0.1 초과(0.02 초과 WARN) | probe | FAIL |
| 5/50/95% 스크롤에서 캔버스가 같음 | probe | FAIL |
| 지나간 뒤에도 안 보이는 리빌 | probe | FAIL |
| 감속 설정에서 `--motion-scale`≠0, 늦게 뜨는 내용, 저절로 움직이는 3D, 무한 애니메이션 | probe | FAIL |
| 탭이 가려져도 루프가 돎 | probe | FAIL |
| 테마별 글자 대비 미달(3D 위 글자 포함) | probe | FAIL |
| 애니메이션이 끝난 뒤에도 `overflow` 상자에 잘린 글자 픽셀 | probe | FAIL |
| 로드 1.5초 뒤에도 끝나지 않은 등장 애니메이션 | probe | WARN |
| 50ms 넘는 작업, 진행 바, 모션 제어·3D 토글 동작, 테마 동기화, 폰 밀도, DPR | probe | WARN |

probe는 헤드리스 Chromium에서 잰다. GPU가 없는 환경의 숫자라 실제 기기보다 보수적이다. 실기기에서는 DevTools Performance로 한 번 더 본다.

## 9. 보고

- `MOTION-SPEC.md`(장면 표, 움직임 목록)
- probe 결과: 프레임 중앙값·p95, CLS, 테마별 대비, 폰/데스크톱 선 개수
- 스크린샷: 데스크톱·폰의 5/50/95%, 감속 설정 50%
- 의도 이탈 목록과 처리, 새로 더한 검사
- 남은 WARN과 이유, 실기기에서 확인하지 못한 것
