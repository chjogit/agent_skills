# Canvas 2D 3D 엔진

`assets/starter/index.html`의 `engine`이 이 문서의 구현이다. WebGL·three.js 없이 선(와이어프레임)만 그린다. 배경 장식에는 이것으로 충분하고, 번들 0KB, 테마 색 동기화가 쉽다.
면 채우기·조명·수천 개 이상의 정점이 필요하면 WebGL로 간다. 그때도 아래의 장면 구간, 감쇠, 멈춤, 텔레메트리 규칙은 그대로 쓴다.

## 1. 한 프레임의 흐름

```
scroll 이벤트 ─ scrollY 저장 ─┐
resize/ResizeObserver ─ measure() (크기, DPR, 장면 구간, 밀도)    ← 레이아웃 읽기는 여기서만
테마 변경 ─ readColors()  (getComputedStyle → RGB)               ← 스타일 읽기는 여기서만
                              ▼
requestAnimationFrame(frame)
  update(dt):  t = scrollY / maxScroll → 장면 가중치 → 목표 카메라 → 감쇠
  render():    장면마다 선분 생성 → 근평면 자르기 → 투영 → 깊이 4단계로 묶어 stroke
  publish():   진행 바 --progress, window.__motion, HUD(250ms마다)
```

## 2. 카메라와 투영

```js
// 월드 → 카메라 공간: 이동, yaw(오른쪽으로 돌기 +) 되돌리기, pitch(내려다보기 +) 되돌리기
const dx = p.x - cam.x, dy = p.y - cam.y, dz = p.z - cam.z;
const x1 = cos(yaw) * dx - sin(yaw) * dz,  z1 = sin(yaw) * dx + cos(yaw) * dz;
const y2 = cos(pitch) * dy + sin(pitch) * z1, z2 = -sin(pitch) * dy + cos(pitch) * z1;
// 원근 투영: f = fov × 화면 높이
sx = w / 2 + x1 * f / z2;   sy = h / 2 - y2 * f / z2;
```

- 목표 지점을 화면 가운데에 두는 yaw = `atan2(목표.x − cam.x, 목표.z − cam.z)`, pitch = `atan2(cam.y − 목표.y, 수평 거리)`.
- 초안에 흔한 `scale = fov / (fov + z)`는 z가 −fov 근처에서 0으로 나눈다. 카메라 공간 z를 쓰고 근평면에서 자른다.

### 근평면 자르기

```js
if (p.z < NEAR && q.z < NEAR) return;            // 둘 다 카메라 뒤
if (p.z < NEAR || q.z < NEAR) {                   // 하나만 뒤: 교점으로 바꾼다
  const k = (NEAR - p.z) / (q.z - p.z);
  const cut = lerp(p, q, k); cut.z = NEAR;
  if (p.z < NEAR) p = cut; else q = cut;
}
```

## 3. 장면 구간과 교차 페이드

- 섹션의 `data-scene`과 위치로 구간을 정한다: `start = (섹션 top − 화면 높이/2) / maxScroll`, `end = (섹션 bottom − 화면 높이/2) / maxScroll`. 첫 구간은 −1부터, 마지막은 2까지 늘려 양 끝이 비지 않게 한다.
- 가중치: `smoothstep(start−0.06, start+0.06, t) × (1 − smoothstep(end−0.06, end+0.06, t))`, 합이 1이 되게 나눈다.
- 목표 카메라 = 장면별 자세의 가중 평균. 같은 장면이 이어지는 섹션은 같은 `data-scene`을 단다.

## 4. 프레임레이트와 무관한 감쇠

```js
const k = 1 - Math.exp(-dt * rate / motionScale);   // rate 4.5 ≈ 0.5초에 90% 도달
cam.z += (target.z - cam.z) * k;
```
`dt`는 50ms로 상한을 둔다(탭 복귀 직후 큰 점프 방지).

## 5. 그리기 비용

- 선분을 깊이(z / FAR)로 4단계 버킷에 모으고 버킷마다 한 번 `stroke()`. 장면 4개 × 4 = 프레임당 최대 16번(강조 층 포함 20번).
- 형상(격자 좌표, 리본 점 개수, 고리 분할)은 밀도별로 `build()`에서 한 번 만든다. 매 프레임 바뀌는 것은 시간에 따른 좌표뿐.

| 밀도 | 조건 | 격자 간격 | 리본 × 점 | 고리 분할 |
|---|---|---|---|---|
| 0 | 폭 < 768 또는 느린 기기 | 2 | 3 × 24 | 36 |
| 1 | 폭 < 1200 | 1 | 4 × 40 | 64 |
| 2 | 그 이상 | 0.5 | 6 × 64 | 96 |

- 적응 품질: `dt > 22ms`가 90프레임 누적되면 밀도를 한 단계 내린다. 리사이즈하면 폭 기준으로 다시 정한다.
- DPR은 2로 제한. 캔버스 크기 = CSS 크기 × DPR, `ctx.setTransform(dpr, 0, 0, dpr, 0, 0)`.

## 6. 루프를 돌릴 때와 멈출 때

| 상태 | 루프 |
|---|---|
| 3D 켬, 모션 켬, 탭 보임 | 연속(rAF) |
| 모션 끔 | 정지, 스크롤·리사이즈·테마·단계 변경 때 한 장 |
| 3D 끔 | 정지, 캔버스 비움, `opacity: 0` |
| 탭 숨김 | 정지(`visibilitychange`) |

## 7. 텔레메트리 계약

```js
window.__motion = { scene, t, cam, segments, fps, density, motionScale, threeD, running, drawCount };
```
`motion_probe.py`는 `running`(숨김 정지, 3D 끔), `segments`(폰 밀도), `drawCount`(숨김 중 그리기)를 읽는다. 이름을 바꾸지 않는다.

## 8. 장면 추가하기

1. `POSES`에 카메라 자세를 더한다(목표를 화면 가운데에 두는 yaw/pitch부터 계산).
2. `draw.<이름>(weight)`를 만든다: `fresh()` 버킷 → `segment(a, b, buckets)` → `strokeBuckets(buckets, colors.line, 기본투명도 × weight, 선두께)`. 기본 투명도는 0.08~0.25.
3. 밀도별 개수를 `build()`에 넣는다. 데스크톱 1,500선, 폰 400선을 넘지 않는다.
4. 섹션에 `data-scene="<이름>"`을 달고 `MOTION-SPEC.md`의 장면 표에 이유를 적는다.
5. `motion_probe.py`로 폰/데스크톱 선 개수와 p95를 확인한다.
