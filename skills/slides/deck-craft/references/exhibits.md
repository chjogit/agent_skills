# 증거 그림과 이름 붙은 레이아웃

참고: claude-powerpoint-skills(Oria, MIT)의 그림 고르기·잉크 줄이기, high-quality-slides(MIT)와 guizang-ppt-skill(AGPL-3.0)의 "이름 붙은 레이아웃만 쓴다"는 생각. 표와 이름은 이 저장소에서 새로 정했다.

## 1. 메시지 관계 → 그림

| relation | 메시지 예 | 쓸 그림 `exhibit` | 피할 것 |
|---|---|---|---|
| `comparison` 비교 | A가 B보다 크다 | `bar` (가로 막대, 큰 순) | 파이, 3D |
| `trend` 추이 | 시간에 따라 늘었다 | `line`, 기간이 적으면 `column` | 가로 막대 |
| `composition` 구성 | 전체 중 무엇이 큰가 | `stacked-bar`, 조각 5개 이하면 `pie` | 조각 6개 이상 파이 |
| `bridge` 변화 분해 | 무엇이 차이를 만들었나 | `waterfall` | 두 막대만 |
| `distribution` 분포 | 어디에 몰려 있나 | `histogram`, `box` | 평균 하나 |
| `correlation` 상관 | 함께 움직인다 | `scatter` | 이중 축 선 |
| `flow` 흐름·과정 | 순서대로 일어난다 | `process`, `timeline`, `gantt` | 글머리 나열 |
| `ranking` 순위 | 1위는 무엇인가 | `bar` (정렬) | 정렬 안 한 막대 |
| `framework` 틀 | 둘로 나누면 넷이 나온다 | `matrix`, `table` | 의미 없는 도형 |
| `single-number` 숫자 하나 | 이 숫자가 답이다 | `big-number` | 숫자를 차트로 |

그림마다: 행동 제목, 강조 하나(답이 되는 막대·점), 비교 기준(목표, 작년, 경쟁사), 필요한 라벨만. 눈금선·테두리·범례 상자는 지운다.

## 2. 레이아웃 목록

| layout | 쓰는 곳 |
|---|---|
| `cover` | 표지: 제목, 발표자, 날짜 |
| `exec-summary` | 지배 메시지 + 이유 3~5개 + 요청 |
| `section` | 섹션 구분 (15장 넘는 덱) |
| `chart-focus` | 그림 하나 + 해석 1~3줄 |
| `chart-notes` | 그림 왼쪽, 해석 오른쪽 (학회 결과 장) |
| `big-number` | 숫자 하나와 그 뜻 |
| `three-stat` | 숫자 셋을 나란히 |
| `two-column-compare` | 두 안 비교 |
| `table` | 표 (행 7개 이하, 정렬, 숫자 오른쪽 맞춤) |
| `timeline` | 일정, 단계 |
| `process-flow` | 순서 있는 흐름 |
| `matrix-2x2` | 2×2 틀 |
| `quote` | 인용 한 개와 출처 |
| `image-caption` | 실제 사진·화면 + 설명 |
| `ask` | 요청: 무엇을, 얼마, 언제까지, 누가 |
| `conclusions` | 결론 3개 안팎 + 연락처 |
| `references` | 참고문헌 |
| `appendix` | 부록 |

목록에 없는 레이아웃이 필요하면 이 표에 먼저 더하고 `deck_plan.py`의 `LAYOUTS`에 넣는다.
