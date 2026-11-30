# 레퍼런스 축: 로고를 같은 기준으로 비교한다

참고: [Logggos](https://www.logggos.club/) (2026-11-30 열람). 디자이너 두 사람이 고른 로고 1,000개를 모은 갤러리다.
갈래별 수는 Tech 393, DTC 167, Agencies 138, Other 302개다. 로고마다 업종, 글자 스타일, 색, 모양 태그를 붙인다.
로고의 권리는 각 브랜드에 있다. 이 문서는 갤러리의 **분류 축만** 빌려 우리 말로 풀었다. 로고 파일은 받지도 옮기지도 않는다.

축을 쓰는 이유: "깔끔한 느낌"은 비교할 수 없다. "대문자, 넓은 자간, 파랑, 육각형, K"는 비교할 수 있다.
같은 업종 레퍼런스를 같은 축으로 적으면, 대부분이 고른 값과 새 로고가 다를 축이 보인다.

## 1. 업종 (type → category)

갤러리는 Tech, DTC, Agencies, Other로 나누고, 그 아래를 Finance & Payments, Food, Beauty, Security 같은 업종으로 나눈다.
레퍼런스는 **같은 업종에서 3개 이상** 모은다. 다른 업종만 보면 업종의 관습(예: 금융은 파랑)을 모른 채 따르거나 깬다.

## 2. 글자 스타일 (style)

| 값 | 주는 인상 | 작은 크기에서 조심할 것 | 만드는 법 |
|---|---|---|---|
| Sans-Serif | 중립, 기술, 읽기 쉬움 | 업종 안에서 묻히기 쉽다 | `--font` 산세리프 |
| Serif | 전통, 신뢰, 편집 | 세리프가 24px에서 뭉갠다: 심볼은 따로 | `--font` 세리프 |
| Slab-Serif | 단단함, 도구 | 획이 두꺼워 자간을 넓혀야 한다 | `--font` 슬랩 |
| Script | 손맛, 개인 브랜드 | 파비콘으로 못 쓴다: 이니셜 심볼 필수 | `--font` 스크립트 + `--no-wordmark` 판 |
| Condensed | 밀도, 속도 | 글자 안 공간이 좁아 1색 인쇄에서 막힌다 | `--width condensed` |
| Extended | 넓은 화면, 고급 | 긴 이름은 가로로 넘친다 | `--width extended` |
| Italic | 움직임 | 기울기 10° 이상은 흔들려 보인다 | `--italic` (10°) |
| Lowercase | 친근함, 앱 | 대문자보다 높이가 낮아 심볼과 균형을 다시 맞춘다 | `--case lower` |
| Uppercase | 권위, 간판 | 자간이 좁으면 덩어리로 보인다 | `--case upper` |
| Unique | 커스텀 레터링 | 검사기로 못 본다: 실제 크기 렌더로 본다 | 패스로 직접 그림 |

## 3. 색 (color)

갤러리 필터는 9가지다: Blue, Brown, Gray, Green, Orange, Pink, Purple, Red, Yellow.
`logo_check.py`는 브랜드 색(가장 많이 쓴 무채색 아닌 색)을 같은 이름으로 부르고, 색이 없으면 black·white·gray로 부른다.
브리프에 색이 정해져 있으면 `--color blue`로 맞는지 확인한다. 이름이 같아도 명도 대비는 따로 본다(`--bg`).

## 4. 모양과 글자 태그 (tags)

| 태그 | logo_gen |
|---|---|
| Circle, Square, Triangle, Pentagon, Hexagon, Star, Arrow, Wave | `--mode primitive --shape <이름>` (이니셜을 `<mask>`로 뚫음) |
| Cube | `--mode isometric` |
| Negative space | `negative_space`, `primitive`, `golden_ratio`, `isometric` 모두 마스크 컷아웃 |
| Letter A–Z | 모든 모드가 이니셜을 태그로 남긴다(`letter:K`) |
| Two words, Three words | `--brand "Kiri Labs"` → 이니셜 2자, 태그 `words:2` |

`logo_gen.py`는 이 축을 SVG의 `data-logo-tags`에 적는다(`shape:hexagon;letter:K;color:blue;case:upper;width:extended`).

## 5. 보드 쓰는 법

1. 같은 업종에서 3개 이상 고른다. 한 줄에 이름, 링크, style, color, tags, 배울 점 하나.
2. `board_check.py`가 축마다 가장 흔한 값을 보여 준다.
3. 그중 1~2축을 골라 '다르게 할 축'에 이유와 함께 적는다. 나머지 축은 업종 관습을 따라도 된다.
4. 시안을 만들고 `board_check.py board.md drafts/`로 확인한다. 다르다고 적은 축에서 다수와 같으면 FAIL이다. 모양·글자·색이 한 레퍼런스와 모두 같아도 FAIL이다.
5. 보드에는 링크만 둔다. 남의 로고를 내려받거나 따라 그리지 않는다.
