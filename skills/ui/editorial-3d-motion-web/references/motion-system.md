# 모션 시스템

## 1. 토큰

```css
:root {
  --motion-scale: 1;                              /* 1 보통, 2 절반 속도, 0 끔 */
  --dur-1: calc(120ms * var(--motion-scale));    /* 상태 피드백: 호버 색, 눌림 */
  --dur-2: calc(240ms * var(--motion-scale));    /* 작은 이동: 자석 버튼, 토글 */
  --dur-3: calc(480ms * var(--motion-scale));    /* 패널 전환, 교차 페이드 */
  --dur-4: calc(800ms * var(--motion-scale));    /* 등장: 줄 단위 리빌 */
  --stagger: calc(70ms * var(--motion-scale));
  --ease-out: cubic-bezier(0.2, 0.7, 0.2, 1);    /* 들어오는 것 */
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1); /* 두 위치 사이를 오가는 것 */
  --ease-in: cubic-bezier(0.5, 0, 0.75, 0);      /* 나가는 것 */
}
[data-motion="slow"] { --motion-scale: 2; }
[data-motion="off"]  { --motion-scale: 0; }
@media (prefers-reduced-motion: reduce) { html:not([data-motion]) { --motion-scale: 0; } }  /* JS가 돌기 전 */
```

- 거리: 리빌 이동은 화면 기준 8~24px 또는 줄 높이만큼(`translateY(105%)` 안에서 잘라 보이기). 그 이상 날아오지 않는다.
- 크기 변화: `scale`은 0.96~1.02 안에서. 눌림 0.98.
- 지연 합계: 한 묶음의 stagger 합은 600ms 이하(줄 8개 × 70ms).
- 퇴장은 등장의 약 0.7배, `--ease-in`.
- 같은 화면에서 동시에 시작하는 주된 움직임은 하나.

## 2. JS에서도 같은 값

```js
const SCALE = { normal: 1, slow: 2, off: 0 };
el.animate(keyframes, { duration: 1100 * motionScale, easing: "cubic-bezier(0.2, 0.7, 0.2, 1)" });
// motionScale === 0 이면 animate를 부르지 말고 최종 상태를 바로 적용한다 (duration 0 애니메이션은 한 프레임 깜빡임을 만든다)
time += dt / motionScale;                     // 3D 시간 흐름: 절반 속도면 절반만 흐른다
const k = 1 - Math.exp(-dt * 4.5 / motionScale); // 감쇠도 같이 느려진다
```

## 3. 스크롤과 모션

| 종류 | 예 | 구현 |
|---|---|---|
| 스크롤에 **연결** (진행도 = 위치) | 진행 바, 3D 카메라 | `scroll` 핸들러는 `scrollY`만 저장 → rAF에서 `t = scrollY / maxScroll` |
| 스크롤로 **시작** (한 번 재생) | 줄 리빌, 패널 등장 | IntersectionObserver, 들어오면 클래스 추가 후 `unobserve` |
| 스크롤 **구간 동기화** | 스티키 단계 | IntersectionObserver `rootMargin: "-45% 0px -45% 0px"` → 활성 단계 하나 |

CSS 스크롤 타임라인(`animation-timeline: scroll()` / `view()`)은 지원 브라우저에서 JS 없이 같은 효과를 낸다. 쓸 때는 `@supports (animation-timeline: view())` 안에 두고, 지원하지 않는 브라우저에서는 IntersectionObserver 버전이 동작하게 한다. 지속 시간 대신 범위(`animation-range`)로 정하므로 `--motion-scale`이 0일 때는 `animation: none`으로 끈다.

## 4. 마이크로 인터랙션 규칙

| 이름 | 규칙 |
|---|---|
| 진행 바 | `transform: scaleX(var(--progress))`, `transform-origin: 0 50%`. width를 바꾸지 않는다 |
| 줄 리빌 | 줄마다 `overflow: clip` 래퍼 + 안쪽 `translateY(105%)`. `--i`로 순서. JS 없으면 보임 |
| 자석 버튼 | 들어올 때 `getBoundingClientRect` 한 번, 움직일 때 `--mx/--my`만 갱신. 최대 ±6px. `(pointer: fine)`이고 모션이 켜졌을 때만 |
| 스티키 단계 | 단계 글은 `aria-current="step"`, 상태 패널은 `aria-live="polite"`. 3D `planes` 장면의 해당 층을 강조 |
| 이징 데모 | 세 곡선을 같은 거리·같은 시간으로 나란히. 시간도 `motionScale`을 곱한다 |
| 테마 전환 | 색 전환은 `--dur-1`. 3D는 다음 프레임에 새 색으로 그린다 |

## 5. 모션을 끌 때 (motion-scale 0)

- CSS 전환은 0ms가 되어 즉시 최종 상태.
- JS: 리빌 전부 즉시 표시, 자석 버튼 끔, Web Animations 호출 대신 최종 상태 적용.
- 3D: 카메라는 장면 자세로 바로 이동(감쇠 없음), 시간 흐름 0, 연속 루프 정지, 스크롤·리사이즈·테마 변경 때만 한 장씩 그린다.
- 진행 바는 위치 정보이므로 유지한다.
