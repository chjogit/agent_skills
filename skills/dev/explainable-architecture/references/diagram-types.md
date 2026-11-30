# 도면 고르기와 한 파일 HTML 도면

참고: [diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT, Copyright (c) 2025 Cathryn Lavery, 2026-11-30 열람).
도면 종류를 질문에 맞춰 고르는 법, 바뀐 점만 보여 주는 도면, 범위를 감싸는 띠, 한 파일로 끝나는 HTML/SVG 도면이라는 생각을 빌려 우리 말로 다시 썼다.
그 저장소의 템플릿, 아이콘, 글꼴 규칙은 옮기지 않았다.

## 1. 그리기 전에: 그릴 가치가 있나

읽는 사람이 잘 쓴 한 문단보다 도면에서 더 배우는지 먼저 묻는다. 아니면 그리지 않는다.

| 이런 것이면 | 도면 대신 |
|---|---|
| 항목 나열 | 표나 목록 |
| 두 안의 장단점 비교 | 표 |
| 상자 하나에 라벨 하나 | 한 문장 |
| 저장소에 두고 자주 바뀌는 구조 | Mermaid (diff가 보이고 GitHub가 그린다) |

## 2. 질문에 맞는 도면을 고른다

도면 종류는 "무엇을 보여 주고 싶나"가 아니라 **읽는 사람의 질문**으로 고른다.

| 읽는 사람의 질문 | 도면 | 이 스킬에서 |
|---|---|---|
| 무엇이 무엇과 이야기하나 | 구조도 (C4 맥락·컨테이너·컴포넌트) | `%% level:` + `arch_lint.py` |
| 어떤 순서로 일이 일어나나 | 순서도 (sequence) | Mermaid `sequenceDiagram` |
| 어떤 조건에서 어디로 가나 | 흐름도 (flowchart) | 분기마다 ADR |
| 어떤 상태가 있고 무엇이 바꾸나 | 상태도 (state) | Mermaid `stateDiagram-v2` |
| 데이터가 어떻게 묶여 있나 | ER 도면 | Mermaid `erDiagram` |
| 누가 무엇을 맡나 | 스윔레인 | `subgraph` 하나 = 한 담당 |
| 언제 무엇이 바뀌나 | 타임라인 | Mermaid `timeline` |
| 이번 변경으로 무엇이 바뀌나 | **변경 도면** (3절) | `%% view: delta` |
| 무엇이 어떤 권한·네트워크 안에 있나 | **범위 띠** (4절) | `subgraph` + 띠 이름 |

한 도면은 한 질문에만 답한다. 질문이 둘이면 도면도 둘이다.
그리기 전에 고른 종류, 계층, 상자 수, 이번에 뺀 것을 한 줄씩 적는다.

## 3. 변경 도면: 바뀐 것만 눈에 띄게

마이그레이션이나 리팩터링을 설명할 때 '전'과 '후' 두 장을 나란히 두면, 읽는 사람이 다른 그림 찾기를 해야 한다.
한 장에 **후** 구조를 그리고, 모든 상자에 바뀐 종류를 표시한다.

| 표시 | 뜻 | 보이는 법(권장) |
|---|---|---|
| `added` | 새로 생김 | 강조색 테두리 |
| `removed` | 없어짐 | 점선, 흐린 색, 취소선 라벨 |
| `changed` | 책임이나 기술이 바뀜 | 강조색 배경 옅게 |
| `moved` | 다른 범위·서비스로 옮겨 감 | 라벨에 "← 원래 위치" |
| `kept` | 그대로 | 기본 모양 |

```mermaid
%% level: container
%% view: delta
flowchart LR
  api[API]:::kept -->|시세 요청 / 동기 / 실패: 캐시 값| cache[(Redis 캐시)]:::added
  api -->|시세 조회 / 동기 / 실패: 롤백| db[(Neon DB)]:::kept
  cron[수집 크론]:::removed -.->|일괄 수집 / 비동기 / 실패: 다음 실행| db
  classDef added stroke:#0a7,stroke-width:2px
  classDef removed stroke-dasharray:4 4,color:#888
  classDef kept fill:none
```

`arch_lint.py`는 `%% view: delta` 도면에서 표시가 없는 상자를 FAIL로 본다. 바뀐 상자가 하나도 없어도 FAIL이다(변경 도면이 아니다).
범례는 도면 밑에 한 줄로 적는다: `added 새로 생김 · removed 없어짐 · changed 바뀜 · moved 옮김`.

## 4. 범위 띠: 경계를 상자로 감싼다

"어떤 상자가 내부망 안에 있나", "관리자만 닿는 곳은 어디인가"는 화살표로는 안 보인다.
`subgraph`로 범위를 감싸고, 띠 이름에 **무엇이 경계를 만드는지**를 적는다.

```mermaid
%% level: container
flowchart LR
  subgraph public[공개 인터넷: 인증 없음]
    web[웹 앱]
  end
  subgraph vpc[VPC: 사설망, 관리자 VPN으로만 접근]
    api[API]
    db[(DB)]
  end
  web -->|분석 요청 / 동기 / 실패: 오류 화면| api
  api -->|조회 / 동기 / 실패: 롤백| db
```

- 띠는 겹치지 않고 안으로만 들어간다(VPC 안에 서브넷).
- 띠 이름이 "Backend"처럼 경계의 이유를 말하지 않으면 다시 쓴다.
- 경계를 넘는 화살표에는 인증 방식을 라벨에 넣는다.

## 5. 한 파일 HTML/SVG로 내보낼 때

슬라이드, 블로그, 보고서에 넣을 도면은 Mermaid 렌더 대신 손으로 다듬은 HTML+SVG 한 파일로 만들 수 있다.
이때 지킬 것은 `scripts/svg_check.py`가 확인한다.

1. **한 파일**: 더블클릭으로 오프라인에서 열린다. 스크립트·이미지·CSS를 밖에서 받지 않는다(웹 글꼴만 예외, `--offline`이면 그것도 FAIL).
2. **이름과 설명**: `<svg role="img" aria-labelledby="t d">` + `<title id="t">` + `<desc id="d">`. 화면 낭독기가 제목과 한 줄 설명을 읽는다.
3. **밝은 판과 어두운 판**: 색은 CSS 변수로 두고 `@media (prefers-color-scheme: dark)`에서 바꾼다. 두 판 모두 글자 대비 4.5:1 이상.
4. **강조색 하나, 초점 1~2개**: 읽는 사람이 먼저 볼 상자만 강조색을 쓴다. 나머지는 무채색.
5. **그림자 없음**: 테두리 1px로 층을 나눈다. 그림자는 정보가 아니다.
6. **4px 격자**: 좌표, 너비, 간격을 4의 배수로 맞춘다. 줄이 맞아 보이는 가장 싼 방법이다.
7. **글자가 겹치지 않음**: 라벨끼리 겹치거나 상자 밖으로 나가면 FAIL.
8. **움직임은 선택**: 애니메이션을 넣으면 `prefers-reduced-motion`에서 완성된 정지 화면을 보여 준다.

```bash
python scripts/svg_check.py diagram.html [--offline] [--grid 4]
```

## 6. 다른 형식에서 옮길 때

draw.io, Excalidraw, PlantUML, Mermaid로 된 도면을 다시 그릴 때는 모양보다 **내용**을 옮긴다.

1. 상자와 화살표 목록을 먼저 뽑는다(이름, 방향, 라벨).
2. 그 목록을 Mermaid로 적고 `arch_lint.py`를 통과시킨다. 라벨 없는 화살표는 여기서 드러난다.
3. 통과한 목록으로 HTML/SVG를 그리고 `svg_check.py`를 돌린다.
4. 원본에 있던 상자를 뺐다면 이유를 적는다(계층이 다름, 중복 등).
