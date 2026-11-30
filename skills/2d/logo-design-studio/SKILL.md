---
name: logo-design-studio
description: 브랜드 로고·심볼·워드마크·모노그램을 SVG로 만들거나 고칠 때 사용("로고 만들어줘", "로고 시안 뽑아줘"). 같은 업종 레퍼런스를 업종·글자 스타일·색·모양 축으로 보드에 모으고(board_check.py), 20가지 로고 기법 중 2~3개만 골라 logo_gen.py로 시안을 만들고, logo_check.py로 투명 배경, 마스크 컷아웃, 글자 윤곽화, 밝은·어두운 배경 대비, 1색 인쇄, 파비콘 크기를 검사한다.
license: MIT
---

# Logo Design Studio

로고는 그림이 아니라 **어디에 찍혀도 같은 브랜드로 읽히는 모양**이다. 흰 화면의 시안 한 장이 아니라 검은 배경, 1색 도장, 24px 파비콘에서도 살아남아야 끝난다.
원문은 저장소 소유자가 썼고(MIT), 이 저장소 형식으로 옮기며 코드를 scripts/로 뺐다. 레퍼런스 축(업종, 글자 스타일 10, 색 9, 모양·글자 태그)은 로고 갤러리 [Logggos](https://www.logggos.club/)의 분류를 참고해 우리 말로 풀었다(`references/reference-axes.md`). 갤러리의 로고는 각 브랜드 것이라 옮기지 않는다. 아이콘 세트 규칙은 `2d-visual-system`이 맡고, 이 스킬은 브랜드 마크 하나를 맡는다.

**고정할 것**: 기법은 시안당 2~3개(형태 1 + 글자 1 + 선택 렌더링 1), 투명 배경, 컷아웃은 `<mask>`, 순수 벡터(래스터 금지), 배경마다 한 파일(밝은 배경용 + `--on-dark`).
**변수로 둘 것**: 브랜드 이름·이니셜, 색(기본 `#0F172A` + `#2563EB`), 고른 기법, 글꼴(`--font`), 워드마크 스타일(`--case`, `--width`, `--italic`), 레퍼런스와 다르게 할 축, 시안 수(요청 없으면 2~3개).

## 20가지 기법 (고르는 표)

| 갈래 | 기법 | logo_gen 모드 |
|---|---|---|
| 형태·기하 | 네거티브 스페이스, 게슈탈트(닫힘·근접·연속), 황금비 1:1.618, 그리드 시스템, 모노라인, 기하 단순화, 겹침, 착시·불가능 도형 | `negative_space`, `golden_ratio`, `monoline_monogram`, `primitive --shape` (원·사각·삼각·오각·육각·별·화살표·물결) |
| 글자 | 커닝·트래킹, 합자, 커스텀 레터링, 모노그램, 캘리그래피, 앰비그램 | `monoline_monogram`, 모든 모드의 워드마크 `--case upper·lower·title`, `--width condensed·normal·extended`, `--italic` |
| 렌더링·체계 | 벡터 패스·베지어, 불리언 연산, 그라데이션·메시, 아이소메트릭, 하프톤·패턴, 다이내믹·제너레이티브 아이덴티티 | `isometric`, `generative`, 마스크(불리언 빼기) |

표에 모드가 없는 기법(합자, 캘리그래피, 앰비그램, 착시, 하프톤)은 직접 패스로 그리고 같은 검사를 통과시킨다. 기법을 4개 이상 겹치면 작은 크기에서 뭉개진다.

## 절차

1. **브리프**: 이름, 업종, 어조(미니멀·대담·테크·럭셔리), 쓰일 곳(앱 아이콘, 간판, 인쇄)과 배경색. 색이 없으면 기본 팔레트.
2. **레퍼런스 보드**: 같은 업종 로고 3개 이상을 Logggos 같은 갤러리에서 고르고, 한 줄에 링크·글자 스타일·색·모양 태그·배울 점을 적는다(`board.md`, 형식은 `references/reference-axes.md`). `board_check.py`가 보여 주는 축별 다수 값을 보고, 1~2축을 '다르게 할 축'에 이유와 함께 적는다. 링크만 두고 로고 파일은 받지 않는다.
3. **기법 고르기**: 형태 기법 1개 + 글자 처리 1개. 고른 이유를 한 줄로 적는다(예: "K의 획을 사각형에서 빼서 이니셜과 방패를 한 모양에").
4. **생성**: `logo_gen.py`로 시안을 만든다. 글꼴 파일이 있으면 `--font`로 글자를 패스로 바꾼다. 어두운 배경에 쓰이면 `--on-dark` 판도 만든다. 워드마크는 보드에서 정한 축대로 `--case`, `--width`, `--italic`을 준다.
5. **검사**: `logo_check.py`가 exit 0. 쓰일 배경을 알면 `--bg`, 브리프 색이 있으면 `--color`로 준다. 보드가 있으면 `board_check.py board.md drafts/`도 exit 0.
6. **전달**: 시안마다 파일 경로, 쓴 기법(스크립트가 출력), 어느 배경용인지(`reads_on`), 레퍼런스 태그(`tags`)와 다르게 한 축을 한 줄로.

## 의도 이탈 제거

- **받는 그대로**: 받는 사람은 SVG 코드가 아니라 **흰 배경, 검은 배경, 24px 파비콘에 놓인 로고**를 본다. 쓰일 배경 위에서 실제 크기로 렌더해(예: `examples/after/preview.html` 같은 판) 모양이 읽히는지 본다.
- 흰 도형을 덮어 구멍을 흉내 낸 것, 흰 배경 사각형, 윤곽화 안 된 `<text>`는 다른 배경·다른 컴퓨터에서 깨진다. 마스크·투명·`--font`로 바꾼다.
- 레퍼런스를 내려받아 덧그리거나, 모양·이니셜·색이 한 레퍼런스와 모두 같은 시안은 남의 로고다. `board_check.py`가 FAIL로 잡는다. 보드에는 링크만 둔다.
- 요청에 없던 장식(그라데이션, 그림자, 반투명 겹침)은 1색 인쇄에서 사라진다. 실루엣만으로 알아볼 수 있는지 먼저 본다. 없애거나 이유를 남긴다.
- 사람이 먼저 찾은 어긋남(예: 작은 크기에서 점이 사라짐)은 검사 항목이나 생성 기본값에 더한다.

## 검사

경로는 이 스킬 폴더 기준이다.

```bash
python scripts/logo_gen.py --brand "KIRI" --mode negative_space --font Bold.ttf --out logo.svg
python scripts/logo_gen.py --brand "KIRI" --all --font Bold.ttf [--on-dark] --out-dir drafts/   # 모드 5개 한 번에
python scripts/logo_gen.py --brand "KIRI" --mode primitive --shape hexagon --case lower --width extended --font Bold.ttf --out logo.svg
python scripts/logo_check.py drafts/ [--bg "#FFFFFF"] [--favicon 24] [--max-colors 3] [--color blue]
python scripts/board_check.py board.md drafts/   # 레퍼런스 3개 이상, 다르게 할 축, 너무 닮은 시안
```

| 항목 | 판정 |
|---|---|
| XML 오류, viewBox 없음, 래스터 `<image>` | FAIL |
| 화면 전체를 덮는 배경 사각형 | FAIL |
| 흰 채움 도형으로 만든 가짜 컷아웃 | FAIL |
| `--bg`로 준 배경에서 주 색(가장 많이 쓴 색)이나 모든 색이 3:1 미만 | FAIL |
| 윤곽화 안 된 `<text>` | WARN |
| `--bg` 없이 흰색·#111 어느 쪽에서도 안 읽힘 (어느 쪽용인지는 `reads_on`) | WARN |
| 투명도·그라데이션·필터, 색 `--max-colors` 초과 | WARN |
| `--favicon` 크기에서 1px보다 가는 선·작은 원 | WARN |
| `--color`로 준 색 이름과 브랜드 색의 계열이 다름 | FAIL |
| 보드: 레퍼런스 3개 미만, 링크 없음, style·color·tags 빠짐, 보드에 이미지를 넣음 | FAIL |
| 보드: '다르게 할 축' 없음, 다르다고 한 축에서 시안이 레퍼런스 다수와 같음 | FAIL |
| 보드: 시안의 모양·이니셜·색이 한 레퍼런스와 모두 같음 | FAIL |
| 보드: 시안이 모든 축에서 다수 값을 따름(묻힘) | WARN |

`logo_gen.py`는 표준 라이브러리만 쓴다. `--font`만 fontTools가 필요하다(`pip install fonttools`). 웹 페이지에 넣은 뒤의 색·대비는 `anti-ui-slop-pro`가 이어서 본다.
